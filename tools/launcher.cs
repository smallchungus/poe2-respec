using System; using System.Diagnostics; using System.IO; using System.Windows.Forms;
class Launcher { [STAThread] static void Main() {
  string d=AppDomain.CurrentDomain.BaseDirectory, py=Path.Combine(d,@"app\py\pythonw.exe");
  if(!File.Exists(py)) { MessageBox.Show("Unzip the whole folder first, then open PoE2 Respec again.","PoE2 Respec"); return; }
  Process.Start(new ProcessStartInfo(py,"-I \""+Path.Combine(d,@"app\respec\app.py")+"\""){UseShellExecute=false}); } }
