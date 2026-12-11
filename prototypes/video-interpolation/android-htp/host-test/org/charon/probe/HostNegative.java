package org.charon.probe;
import java.nio.file.Files;
import java.nio.file.Path;
public final class HostNegative {
  public static void main(String[] args) throws Exception {
    Path sample=Path.of("unavailable-fixture"), output=Path.of("no-evidence");
    try {
      HtpAdmission.capture(sample,sample,output,"PJZ110","SM8750");
      throw new AssertionError("desktop is not proven Android HTP");
    } catch (IllegalStateException e) {
      if (!e.getMessage().contains("Android arm64") || Files.exists(output)) throw e;
      System.out.println("desktop rejected before reading inputs or loading runtime");
    }
  }
}
