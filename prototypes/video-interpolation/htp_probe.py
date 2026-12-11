#!/usr/bin/env python3
"""Original deterministic QDQ convolution probe; no reference-vault models or binaries."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import time

SHAPE=(1,2,8,8)
OUT_SHAPE=(1,2,6,6)
X0=W0=128
Y0=121
XS,WS,YS=0.25,0.5,0.125
# Original signed integer stencil in [output, input, y, x] order.
WEIGHT_OFFSETS=(
    2,-1,1, 0,-2,1, 1,0,-1,  1,1,0, 2,-1,0, -2,1,-1,
    -1,0,2, 1,1,0, 0,-1,-2,  0,-2,1, 0,1,0, 1,-1,2,
)
CASES=("texture","edges")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fixtures(case):
    if case=="texture":
        return bytes(128+((i*37+(i//8)*9+(i//64)*11)%67)-33 for i in range(128))
    if case=="edges":
        return bytes(128+((i*61+(i//8)*17+(i//64)*35)%245)-122 for i in range(128))
    raise ValueError("unknown probe case")


def integer_reference(data):
    if len(data)!=128:
        raise ValueError("wrong input byte count")
    result=[]
    for out_ch in range(2):
        for y in range(6):
            for x in range(6):
                accum=0
                for in_ch in range(2):
                    for ky in range(3):
                        for kx in range(3):
                            inp=(in_ch*8+y+ky)*8+x+kx
                            weight=(out_ch*2+in_ch)*9+ky*3+kx
                            accum+=(data[inp]-X0)*WEIGHT_OFFSETS[weight]
                # All scale products are exactly representable; scaling ratio is one.
                result.append(max(0,min(255,Y0+accum)))
    return bytes(result)


def model_bytes():
    from onnx import TensorProto, checker, helper
    def scalar(name,kind,value):
        return helper.make_tensor(name,kind,[],[value])
    u8,f32=TensorProto.UINT8,TensorProto.FLOAT
    initial=[helper.make_tensor("w",u8,[2,2,3,3],[q+W0 for q in WEIGHT_OFFSETS])]
    for name,scale,zero in (("x",XS,X0),("w",WS,W0),("y",YS,Y0)):
        initial.extend([scalar(name+"_scale",f32,scale),scalar(name+"_zero",u8,zero)])
    nodes=[helper.make_node("DequantizeLinear",["x","x_scale","x_zero"],["xf"],name="input_dequant"),
           helper.make_node("DequantizeLinear",["w","w_scale","w_zero"],["wf"],name="weights_dequant"),
           helper.make_node("Conv",["xf","wf"],["yf"],name="probe_conv",kernel_shape=[3,3]),
           helper.make_node("QuantizeLinear",["yf","y_scale","y_zero"],["y"],name="output_quant")]
    graph=helper.make_graph(nodes,"CharonOriginalQdqConv",
        [helper.make_tensor_value_info("x",u8,SHAPE)],
        [helper.make_tensor_value_info("y",u8,OUT_SHAPE)],initial)
    model=helper.make_model(graph,producer_name="Charon",ir_version=8,
                            opset_imports=[helper.make_opsetid("",13)])
    checker.check_model(model,full_check=True)
    return model.SerializeToString(deterministic=True)


def generate(folder):
    folder.mkdir(mode=0o700)
    model=model_bytes()
    (folder/"probe.onnx").write_bytes(model)
    cases={}
    for name in CASES:
        input_bytes=fixtures(name)
        output=integer_reference(input_bytes)
        (folder/(name+".input.u8")).write_bytes(input_bytes)
        (folder/(name+".expected.u8")).write_bytes(output)
        cases[name]={"input_sha256":digest(input_bytes),"expected_sha256":digest(output),
                     "saturated_lo":output.count(b"\0"),"saturated_hi":output.count(b"\xff")}
    manifest={"model_sha256":digest(model),"input_shape":SHAPE,"output_shape":OUT_SHAPE,
              "layout":"NCHW","dtype":"uint8","cases":cases,"input_scale":XS,"output_scale":YS,
              "target_hint":"SM8750 / HTP v79","hardware_verified":False}
    (folder/"fixture.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
    return manifest


def verify_bytes(fixture_root):
    model=(fixture_root/"probe.onnx").read_bytes()
    manifest=json.loads((fixture_root/"fixture.json").read_text())
    if digest(model)!=manifest["model_sha256"] or model!=model_bytes():
        raise ValueError("fixture model is not the exact original probe graph")
    if set(manifest["cases"])!=set(CASES):
        raise ValueError("incomplete fixture cases")
    records={}
    for name in CASES:
        x=(fixture_root/(name+".input.u8")).read_bytes()
        y=(fixture_root/(name+".expected.u8")).read_bytes()
        if (x!=fixtures(name) or y!=integer_reference(x) or
            digest(x)!=manifest["cases"][name]["input_sha256"] or
            digest(y)!=manifest["cases"][name]["expected_sha256"]):
            raise ValueError("fixture case differs from authored source: "+name)
        records[name]=(x,y)
    return model,records


def execute(fixture_root,out,backend):
    import numpy as np
    import onnxruntime as ort
    model,cases=verify_bytes(fixture_root)
    options=ort.SessionOptions()
    options.intra_op_num_threads=1
    options.inter_op_num_threads=1
    provider="CPUExecutionProvider"
    provider_options=None
    opts={}
    if backend=="qnn-htp":
        if platform.machine().lower() not in ("arm64","aarch64"):
            raise ValueError("HTP mode requires a supported ARM64 runtime and device")
        provider="QNNExecutionProvider"
        opts={"backend_type":"htp","htp_arch":"79","offload_graph_io_quantization":"0",
              "profiling_level":"detailed","profiling_file_path":str((out/"qnn-profile.csv").resolve())}
        options.add_session_config_entry("session.disable_cpu_ep_fallback","1")
        provider_options=[opts]
    if provider not in ort.get_available_providers():
        raise ValueError("requested provider unavailable; no CPU substitution")
    out.mkdir(mode=0o700)
    options.enable_profiling=True
    options.profile_file_prefix=str((out/"ort-profile").resolve())
    session=ort.InferenceSession(model,sess_options=options,providers=[provider],provider_options=provider_options)
    session.disable_fallback()
    active=session.get_providers()
    if not active or active[0]!=provider:
        raise RuntimeError("runtime did not retain the requested provider")
    records={}
    for name,(raw,expected) in cases.items():
        x=np.frombuffer(raw,dtype=np.uint8).reshape(SHAPE)
        start=time.perf_counter_ns()
        (y,)=session.run(["y"],{"x":x})
        elapsed=time.perf_counter_ns()-start
        if y.shape!=OUT_SHAPE or y.dtype!=np.uint8:
            raise RuntimeError("runtime returned wrong tensor shape or dtype")
        actual=y.tobytes()
        (out/(name+".observed.u8")).write_bytes(actual)
        errors=[i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
        records[name]={"exact":not errors,"mismatch_count":len(errors),"first_mismatch_offsets":errors[:8],
                       "observed_sha256":digest(actual),"expected_sha256":digest(expected),
                       "output_values":len(actual),"single_call_ns_including_overhead":elapsed}
    profile=Path(session.end_profiling())
    raw_trace=profile.read_bytes()
    events=json.loads(raw_trace)
    compute_providers=sorted({event.get("args",{}).get("provider") for event in events
                              if event.get("cat")=="Node" and event.get("args",{}).get("provider")})
    profile_csv=out/"qnn-profile.csv"
    qnn_profile=profile_csv.is_file() and profile_csv.stat().st_size>0
    evidence={"backend_requested":backend,"runtime_version":ort.__version__,"actual_session_providers":active,
              "observed_node_providers":compute_providers,"ort_profile_sha256":digest(raw_trace),
              "cpu_fallback_disabled_for_qnn":backend=="qnn-htp","qnn_profile_present":qnn_profile,
              "qnn_profile_sha256":digest(profile_csv.read_bytes()) if qnn_profile else None,
              "requested_htp_arch":79 if backend=="qnn-htp" else None,
              "model_sha256":digest(model),"cases":records,"exact_numerics":all(x["exact"] for x in records.values()),
              "expected_provider_only":compute_providers==[provider],
              "pjz110_v79_hardware_verified":False,
              "requires_external_device_and_qairt_trace_confirmation":backend=="qnn-htp"}
    (out/"result.json").write_text(json.dumps(evidence,sort_keys=True,indent=2)+"\n")
    return evidence


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    gen=sub.add_parser("generate"); gen.add_argument("fixture",type=Path)
    ex=sub.add_parser("run"); ex.add_argument("fixture",type=Path); ex.add_argument("output",type=Path)
    ex.add_argument("--backend",choices=("cpu","qnn-htp"),required=True)
    a=p.parse_args()
    if a.action=="generate":
        generate(a.fixture)
        return 0
    result=execute(a.fixture,a.output,a.backend)
    return int(not (result["exact_numerics"] and result["expected_provider_only"] and
                    (a.backend=="cpu" or result["qnn_profile_present"])))


if __name__=="__main__":
    raise SystemExit(main())
