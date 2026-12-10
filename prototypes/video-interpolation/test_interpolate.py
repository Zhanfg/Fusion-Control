import io
import random
import unittest

from interpolate import run, header, read_frame

W=32
H=32
N=W*H*3//2
HEAD=b"YUV4MPEG2 W32 H32 F30000:1001 Ip A1:1 C420jpeg\n"
F=b"FRAME\n"
UV=bytes([123])*(N-W*H)

class Interpolation(unittest.TestCase):
    def clip(self,*frames):
        out=io.BytesIO()
        stats=run(io.BytesIO(HEAD+b"".join(F+v for v in frames)),out)
        out.seek(0)
        self.assertIn(b"F60000:1001",out.readline())
        return [read_frame(out,N) for _ in range(2*len(frames))],stats

    def test_translation(self):
        rng=random.Random(319)
        r=bytes(rng.randrange(256) for _ in range(W*H))
        def shifted(k):
            return b"".join(bytes(k)+r[y*W:y*W+W-k] for y in range(H))+UV
        a,b=shifted(0),shifted(4)
        rows,stats=self.clip(a,b)
        self.assertEqual([rows[0],rows[2],rows[3]],[a,b,b])
        expected=shifted(2)
        for y in range(H):
            self.assertEqual(rows[1][y*W+4:y*W+W-4], expected[y*W+4:y*W+W-4])
        self.assertEqual(rows[1][-len(UV):],UV)
        self.assertEqual(stats["cut_holds"],0)

    def test_scene_cut(self):
        a,b=bytes(N),bytes([255])*N
        rows,stats=self.clip(a,b)
        self.assertEqual(rows,[a,a,b,b])
        self.assertEqual(stats["cut_holds"],1)

    def test_single_frame_and_static(self):
        frame=bytes([103])*N
        self.assertEqual(self.clip(frame)[0],[frame,frame])
        self.assertEqual(self.clip(frame,frame)[0],[frame]*4)

    def test_bad_input(self):
        for data in (b"",HEAD,HEAD+F+b"s",HEAD.replace(b"Ip",b"Im")+F+bytes(N),
                     HEAD.replace(b"C420jpeg",b"C420p10")+F+bytes(N),HEAD+F+bytes(N)+b"FRAME odd\n"):
            with self.subTest(data=data[:56]), self.assertRaises(ValueError):
                run(io.BytesIO(data),io.BytesIO())

if __name__ == "__main__":
    unittest.main()
