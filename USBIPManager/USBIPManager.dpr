program USBIPManager;

uses
  Vcl.Forms,
  MainForm in 'MainForm.pas' {frmMain},
  USBIPEngine in 'USBIPEngine.pas',
  DeviceMonitor in 'DeviceMonitor.pas',
  SettingsForm in 'SettingsForm.pas' {frmSettings};

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.Title := 'USB/IP Manager for Windows';
  Application.CreateForm(TfrmMain, frmMain);
  Application.Run;
end.
