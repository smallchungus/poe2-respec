// One program, built twice by build_app.py. With the app packed inside it is the installer: no questions, no admin rights, one double-click, and the app opens.
// Without it, it is "PoE2 Respec.exe", which starts the app, and with /uninstall takes it off again. /to FOLDER /quiet installs a copy elsewhere, without shortcuts: that is for tests.
using System; using System.Diagnostics; using System.Drawing; using System.IO; using System.IO.Compression; using System.Linq; using System.Reflection; using System.Threading; using System.Windows.Forms; using Microsoft.Win32;
class Program {
  const string NAME="PoE2 Respec", KEY=@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PoE2 Respec"; static readonly Color BACK=Color.FromArgb(20,22,28), TEXT=Color.FromArgb(244,242,237), GOLD=Color.FromArgb(236,197,108);
  [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool SetProcessDPIAware();
  static string Folder(Environment.SpecialFolder f,string more) { return Path.Combine(Environment.GetFolderPath(f),more); }
  static readonly string HOME=Folder(Environment.SpecialFolder.LocalApplicationData,@"Programs\PoE2 Respec"); static string[] Links { get { return new[]{Folder(Environment.SpecialFolder.Programs,NAME+".lnk"),Folder(Environment.SpecialFolder.DesktopDirectory,NAME+".lnk")}; } }
  static DialogResult Say(string s,MessageBoxButtons b=MessageBoxButtons.OK) { return MessageBox.Show(s,NAME,b); }
  [STAThread] static int Main(string[] a) {
    SetProcessDPIAware(); Application.EnableVisualStyles(); int to=Array.IndexOf(a,"/to"); bool quiet=a.Contains("/quiet"); string here=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
    if(a.Length==2 && a[0]=="/remove") return Remove(a[1]);
    if(a.Contains("/uninstall")) return Ask(here);
    var app=Assembly.GetExecutingAssembly().GetManifestResourceStream("app.zip"); if(app==null) return Open(here);
    bool first; using(new Mutex(true,"PoE2 Respec Setup",out first)) { if(!first) return 0; return Setup(app,to>=0?Path.GetFullPath(a[to+1]):HOME,quiet); } }
  static int Open(string d) {
    string py=Path.Combine(d,@"app\py\pythonw.exe"); if(!File.Exists(py)) { Say("Some files are missing. Run the PoE2 Respec setup again, it repairs everything."); return 1; }
    Process.Start(new ProcessStartInfo(py,"-I \""+Path.Combine(d,@"app\respec\app.py")+"\""){UseShellExecute=false,WorkingDirectory=d}); return 0; }
  static int Setup(Stream app,string to,bool quiet) {
    Exception bad=null; bool done=false; var bar=new Panel{BackColor=GOLD,Height=4,Width=0,Left=0,Top=116};
    var w=new Form{Text=NAME,FormBorderStyle=FormBorderStyle.None,StartPosition=FormStartPosition.CenterScreen,ClientSize=new Size(420,120),BackColor=BACK,Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath)};
    w.Controls.Add(new Label{Text="Setting up PoE2 Respec",ForeColor=TEXT,Font=new Font("Segoe UI Semibold",14),AutoSize=true,Left=26,Top=28}); w.Controls.Add(new Label{Text="It opens by itself in a moment.",ForeColor=Color.FromArgb(143,149,165),Font=new Font("Segoe UI",10),AutoSize=true,Left=28,Top=64}); w.Controls.Add(bar);
    var job=new Thread(()=>{ try { Install(app,to,quiet,x=>{ if(!quiet) w.BeginInvoke((Action)(()=>bar.Width=(int)(w.ClientSize.Width*x))); }); } catch(Exception e) { bad=e; } done=true; if(!quiet) w.BeginInvoke((Action)w.Close); });
    if(quiet) { job.Start(); job.Join(); } else { w.FormClosing+=(s,e)=>e.Cancel=!done; w.Shown+=(s,e)=>job.Start(); Application.Run(w); }
    if(bad==null) return quiet?0:Open(to);
    string why=bad is IOException && Free(to)<MIN?"There is not enough free space. It needs about "+MIN/1000000+" MB.":bad is UnauthorizedAccessException||bad is IOException?"Windows did not let it write its files. Close PoE2 Respec if it is open, and run the setup again. If that does not help, your virus scanner may be holding it back.":"Download the setup again and run it once more.";
    if(quiet) Console.Error.WriteLine(bad); else Say("That did not work, and nothing was changed.\n\n"+why+"\n\n("+bad.Message+")"); return 1; }
  const long MIN=200000000; static long Free(string to) { try { return new DriveInfo(Path.GetPathRoot(to)).AvailableFreeSpace; } catch(ArgumentException) { return long.MaxValue; } }
  // Everything is unpacked next to the old version first. Only when all of it is there do the two change places, so a power cut or a full disk never leaves half an app.
  static void Install(Stream app,string to,bool quiet,Action<double> show) {
    if(Free(to)<MIN) throw new IOException("disk full"); string fresh=to+".new", old=to+".old"; Clear(fresh); long size=0;
    using(var z=new ZipArchive(app)) { long all=z.Entries.Sum(e=>e.Length);
      foreach(var e in z.Entries) { string f=Path.GetFullPath(Path.Combine(fresh,e.FullName)); if(!f.StartsWith(fresh+"\\")) throw new InvalidDataException(e.FullName); if(e.Name=="") continue;
        Directory.CreateDirectory(Path.GetDirectoryName(f)); e.ExtractToFile(f); if(new FileInfo(f).Length!=e.Length) throw new InvalidDataException(e.FullName); size+=e.Length; show(.95*size/all); } }
    Close(to); Clear(old); bool had=Directory.Exists(to); if(had) Move(to,old); try { Move(fresh,to); } catch { if(had) Move(old,to); throw; } try { Clear(old); } catch(Exception) { } show(1); if(!to.Equals(HOME,StringComparison.OrdinalIgnoreCase)) return;
    string exe=Path.Combine(to,NAME+".exe"); dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
    foreach(string l in Links) try { dynamic s=shell.CreateShortcut(l); s.TargetPath=exe; s.WorkingDirectory=to; s.Description="Path of Exile 2 build optimizer"; s.Save(); } catch(Exception) { } // a locked desktop is no reason to stop
    using(var k=Registry.CurrentUser.CreateSubKey(KEY)) { k.SetValue("DisplayName",NAME); k.SetValue("DisplayVersion",FileVersionInfo.GetVersionInfo(exe).ProductVersion); k.SetValue("DisplayIcon",exe); k.SetValue("Publisher","poe2-respec"); k.SetValue("InstallLocation",to); k.SetValue("UninstallString","\""+exe+"\" /uninstall"); k.SetValue("EstimatedSize",(int)(size/1024)); k.SetValue("NoModify",1); k.SetValue("NoRepair",1); } }
  static void Move(string a,string b) { for(int n=0;;n++) try { Directory.Move(a,b); return; } catch(IOException) { if(n>24) throw; Thread.Sleep(200); } } // a virus scanner may still be reading the new files
  static void Clear(string d) { if(Directory.Exists(d)) for(int n=0;;n++) try { Directory.Delete(d,true); return; } catch(Exception) { if(n>9) throw; Thread.Sleep(200); } }
  // Closes this app, and only the copy that is in this folder.
  static void Close(string d) {
    foreach(var p in Process.GetProcesses()) try { if(p.Id!=Process.GetCurrentProcess().Id && p.MainModule.FileName.StartsWith(d+"\\",StringComparison.OrdinalIgnoreCase)) { if(!p.CloseMainWindow() || !p.WaitForExit(2000)) p.Kill(); p.WaitForExit(3000); } } catch(Exception) { } }
  static int Ask(string here) {
    if(Say("Remove PoE2 Respec from this computer?\n\nYour plans and settings stay in "+Folder(Environment.SpecialFolder.LocalApplicationData,"PoE2Respec")+".",MessageBoxButtons.YesNo)!=DialogResult.Yes) return 0;
    string copy=Path.Combine(Path.GetTempPath(),"PoE2 Respec uninstall.exe"); File.Copy(Application.ExecutablePath,copy,true); Process.Start(new ProcessStartInfo(copy,"/remove \""+here+"\""){UseShellExecute=false,WorkingDirectory=Path.GetTempPath()}); return 0; }
  static int Remove(string d) {
    if(!File.Exists(Path.Combine(d,@"app\respec\app.py"))) return 1; // never deletes a folder that is not this app
    Thread.Sleep(500); Close(d); try { Clear(Path.Combine(d,"app")); File.Delete(Path.Combine(d,NAME+".exe")); if(!Directory.EnumerateFileSystemEntries(d).Any()) Directory.Delete(d); } catch(Exception e) { Say("Some files could not be removed. Close PoE2 Respec and try again.\n\n("+e.Message+")"); return 1; }
    if(d.Equals(HOME,StringComparison.OrdinalIgnoreCase)) { foreach(string l in Links) File.Delete(l); Registry.CurrentUser.DeleteSubKeyTree(KEY,false); Say("PoE2 Respec is removed."); } return 0; }
}
