using System;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Reflection;
using System.Security.Cryptography;
using System.Windows.Forms;

class Launcher {
    static string Prepare() {
        using (Stream payload = Assembly.GetExecutingAssembly().GetManifestResourceStream("mesa.zip"))
        using (SHA256 sha = SHA256.Create()) {
            string id = BitConverter.ToString(sha.ComputeHash(payload)).Replace("-", "").Substring(0,24);
            string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "MesaDePrompts");
            string destination = Path.Combine(root, id);
            if (File.Exists(Path.Combine(destination, "ready"))) return destination;
            Directory.CreateDirectory(root);
            using (var gate = new System.Threading.Mutex(false, @"Local\MesaInstall_" + id)) {
                try {
                    gate.WaitOne();
                } catch (System.Threading.AbandonedMutexException) {
                    // A previous extraction stopped early. Retry the incomplete files.
                }
                try {
                    if (File.Exists(Path.Combine(destination, "ready"))) return destination;
                    payload.Position = 0;
                    using (var zip = new ZipArchive(payload, ZipArchiveMode.Read)) {
                        foreach (var entry in zip.Entries) {
                            string target = Path.GetFullPath(Path.Combine(destination, entry.FullName));
                            if (!target.StartsWith(destination + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                                throw new InvalidDataException(entry.FullName);
                            Directory.CreateDirectory(Path.GetDirectoryName(target));
                            entry.ExtractToFile(target, true);
                        }
                    }
                    File.WriteAllText(Path.Combine(destination, "ready"), id);
                } finally {
                    gate.ReleaseMutex();
                }
            }
            return destination;
        }
    }

    [STAThread]
    static int Main(string[] args) {
        try {
            string dir = Prepare();
            var start = new ProcessStartInfo(Path.Combine(dir, "pythonw.exe"), "-I -B boot.py") {
                WorkingDirectory = dir, UseShellExecute = false
            };
            if (args.Length == 1 && args[0] == "--smoke-test") start.Arguments += " --smoke-test";
            start.EnvironmentVariables["TCL_LIBRARY"] = Path.Combine(dir,"tcl","tcl8.6");
            start.EnvironmentVariables["TK_LIBRARY"] = Path.Combine(dir,"tcl","tk8.6");
            using (var child = Process.Start(start)) {
                child.WaitForExit();
                if (child.ExitCode != 0 && args.Length == 0)
                    MessageBox.Show("No se pudo iniciar Mesa de prompts. Comprueba los permisos de la carpeta local.");
                return child.ExitCode;
            }
        } catch (Exception error) {
            if (args.Length == 0) MessageBox.Show(error.Message); else File.WriteAllText("failure.txt",error.ToString());
            return 1;
        }
    }
}

