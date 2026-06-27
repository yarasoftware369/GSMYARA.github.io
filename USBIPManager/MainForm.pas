unit MainForm;

{
  MainForm.pas
  ------------
  Main window for the USB/IP Manager Delphi application.

  Layout:
    ┌─────────────────────────────────────────────────────────────┐
    │  [Toolbar: Refresh | Attach | Detach | Server On/Off | ...] │
    ├──────────────────────┬──────────────────────────────────────┤
    │  LOCAL DEVICES       │  REMOTE DEVICES                      │
    │  (ListView)          │  Host: [___________] [List]          │
    │                      │  (ListView)                          │
    ├──────────────────────┴──────────────────────────────────────┤
    │  Status bar: Last event / error                             │
    └─────────────────────────────────────────────────────────────┘
}

interface

uses
  Winapi.Windows, Winapi.Messages,
  System.SysUtils, System.Classes,
  Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.ComCtrls, Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.ToolWin,
  Vcl.ActnList, Vcl.ImgList, Vcl.Menus,
  USBIPEngine, DeviceMonitor;

type
  TfrmMain = class(TForm)
    { --- Controls (created in code; DFM kept minimal) --- }
    ToolBar1     : TToolBar;
    btnRefresh   : TToolButton;
    btnSep1      : TToolButton;
    btnAttach    : TToolButton;
    btnDetach    : TToolButton;
    btnSep2      : TToolButton;
    btnServer    : TToolButton;
    btnSep3      : TToolButton;
    btnSettings  : TToolButton;

    pnlMain      : TPanel;
    splitter     : TSplitter;
    pnlLeft      : TPanel;
    lblLocal     : TLabel;
    lvLocal      : TListView;

    pnlRight     : TPanel;
    pnlHost      : TPanel;
    lblHost      : TLabel;
    edtHost      : TEdit;
    btnListRemote: TButton;
    lvRemote     : TListView;

    StatusBar1   : TStatusBar;
    tmrHotPlug   : TTimer;

    procedure FormCreate(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
    procedure WndProc(var Message: TMessage); override;

    procedure btnRefreshClick(Sender: TObject);
    procedure btnAttachClick(Sender: TObject);
    procedure btnDetachClick(Sender: TObject);
    procedure btnServerClick(Sender: TObject);
    procedure btnSettingsClick(Sender: TObject);
    procedure btnListRemoteClick(Sender: TObject);
    procedure tmrHotPlugTimer(Sender: TObject);
    procedure lvLocalDblClick(Sender: TObject);
    procedure lvRemoteDblClick(Sender: TObject);

  private
    FEngine : TUSBIPEngine;
    FMonitor: TUSBDeviceMonitor;

    procedure RefreshLocalDevices;
    procedure RefreshRemoteDevices;
    procedure UpdateServerButton;
    procedure SetStatus(const Msg: string; IsError: Boolean = False);

    procedure OnDeviceArrival(Sender: TObject; const Info: TDeviceEventInfo);
    procedure OnDeviceRemoval(Sender: TObject; const Info: TDeviceEventInfo);
    procedure PopulateListView(LV: TListView; const Devices: TDeviceList);
    function  SelectedLocalBusID: string;
    function  SelectedRemoteBusID: string;
  end;

var
  frmMain: TfrmMain;

implementation

uses
  SettingsForm;

{$R *.dfm}

{ ── Form setup ───────────────────────────────────────────────────────────── }

procedure TfrmMain.FormCreate(Sender: TObject);
begin
  Caption := 'USB/IP Manager  –  Windows Client & Server';
  Width   := 900;
  Height  := 560;
  Position := poScreenCenter;
  Color    := clWhite;

  { Engine }
  FEngine := TUSBIPEngine.Create;
  if not FEngine.AutoDetectBinaries then
    SetStatus('WARNING: ' + FEngine.LastError, True);

  { Hot-plug monitor }
  FMonitor := TUSBDeviceMonitor.Create(Handle);
  FMonitor.OnDeviceArrival := OnDeviceArrival;
  FMonitor.OnDeviceRemoval := OnDeviceRemoval;

  { Build the ListView columns }
  with lvLocal do
  begin
    with Columns.Add do begin Caption := 'Bus ID';      Width := 80;  end;
    with Columns.Add do begin Caption := 'VID:PID';     Width := 90;  end;
    with Columns.Add do begin Caption := 'Description'; Width := 260; end;
  end;

  with lvRemote do
  begin
    with Columns.Add do begin Caption := 'Bus ID';      Width := 80;  end;
    with Columns.Add do begin Caption := 'VID:PID';     Width := 90;  end;
    with Columns.Add do begin Caption := 'Description'; Width := 260; end;
    with Columns.Add do begin Caption := 'Status';      Width := 80;  end;
  end;

  RefreshLocalDevices;
  UpdateServerButton;
end;

procedure TfrmMain.FormDestroy(Sender: TObject);
begin
  FMonitor.Free;
  FEngine.Free;
end;

procedure TfrmMain.FormClose(Sender: TObject; var Action: TCloseAction);
begin
  Action := caFree;
end;

{ ── WndProc: forward WM_DEVICECHANGE to the monitor ─────────────────────── }

procedure TfrmMain.WndProc(var Message: TMessage);
begin
  if Assigned(FMonitor) then
    FMonitor.ProcessMessage(Message);
  inherited;
end;

{ ── Hot-plug callbacks ───────────────────────────────────────────────────── }

procedure TfrmMain.OnDeviceArrival(Sender: TObject; const Info: TDeviceEventInfo);
var
  VendorStr: string;
begin
  VendorStr := '';
  if Info.VendorID = VID_MEDIATEK then
    VendorStr := ' [MediaTek / SP Flash Tool]';

  SetStatus(Format('USB device connected: VID=%4.4X PID=%4.4X%s',
    [Info.VendorID, Info.ProductID, VendorStr]));

  // Refresh local list after a short delay so the OS finishes enumeration
  tmrHotPlug.Enabled := True;
end;

procedure TfrmMain.OnDeviceRemoval(Sender: TObject; const Info: TDeviceEventInfo);
begin
  SetStatus(Format('USB device removed: VID=%4.4X PID=%4.4X',
    [Info.VendorID, Info.ProductID]));
  tmrHotPlug.Enabled := True;
end;

procedure TfrmMain.tmrHotPlugTimer(Sender: TObject);
begin
  tmrHotPlug.Enabled := False;
  RefreshLocalDevices;
end;

{ ── Toolbar actions ──────────────────────────────────────────────────────── }

procedure TfrmMain.btnRefreshClick(Sender: TObject);
begin
  RefreshLocalDevices;
  if edtHost.Text <> '' then
    RefreshRemoteDevices;
  SetStatus('Refreshed.');
end;

procedure TfrmMain.btnAttachClick(Sender: TObject);
var
  BusID: string;
  Port : Integer;
begin
  BusID := SelectedRemoteBusID;
  if BusID = '' then
  begin
    ShowMessage('Please select a remote device to attach.');
    Exit;
  end;

  SetStatus('Attaching ' + BusID + ' …');
  if FEngine.Attach(edtHost.Text, BusID, Port) then
  begin
    SetStatus(Format('Attached %s to virtual port %d.', [BusID, Port]));
    RefreshRemoteDevices;
  end
  else
    SetStatus('Attach failed: ' + FEngine.LastError, True);
end;

procedure TfrmMain.btnDetachClick(Sender: TObject);
var
  BusID: string;
  Item : TListItem;
  Port : Integer;
begin
  BusID := SelectedRemoteBusID;
  Item  := lvRemote.Selected;
  if (BusID = '') or (Item = nil) then
  begin
    ShowMessage('Please select an attached remote device to detach.');
    Exit;
  end;

  Port := StrToIntDef(Item.SubItems.Strings[3], -1);
  if Port < 0 then
  begin
    ShowMessage('Device is not attached (no virtual port).');
    Exit;
  end;

  if FEngine.Detach(Port) then
    SetStatus(Format('Detached port %d.', [Port]))
  else
    SetStatus('Detach failed: ' + FEngine.LastError, True);
  RefreshRemoteDevices;
end;

procedure TfrmMain.btnServerClick(Sender: TObject);
begin
  if FEngine.IsServerRunning then
  begin
    FEngine.StopServer;
    SetStatus('USB/IP server stopped.');
  end
  else
  begin
    if FEngine.StartServer then
      SetStatus('USB/IP server started (listening on port 3240).')
    else
      SetStatus('Failed to start server: ' + FEngine.LastError, True);
  end;
  UpdateServerButton;
end;

procedure TfrmMain.btnSettingsClick(Sender: TObject);
var
  frm: TfrmSettings;
begin
  frm := TfrmSettings.Create(Self);
  try
    frm.USBIPPath  := FEngine.USBIPPath;
    frm.USBIPDPath := FEngine.FUSBIPDPath;
    if frm.ShowModal = mrOk then
    begin
      FEngine.USBIPPath  := frm.USBIPPath;
      FEngine.USBIPDPath := frm.USBIPDPath;
    end;
  finally
    frm.Free;
  end;
end;

procedure TfrmMain.btnListRemoteClick(Sender: TObject);
begin
  if Trim(edtHost.Text) = '' then
  begin
    ShowMessage('Enter a hostname or IP address first.');
    edtHost.SetFocus;
    Exit;
  end;
  RefreshRemoteDevices;
end;

{ ── Double-click shortcuts ────────────────────────────────────────────────── }

procedure TfrmMain.lvLocalDblClick(Sender: TObject);
var
  BusID: string;
begin
  BusID := SelectedLocalBusID;
  if BusID = '' then Exit;

  if MessageDlg(Format('Bind device %s to the usbip stub driver?'#13#10
    + '(This makes it shareable over the network)', [BusID]),
    mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    if FEngine.BindDevice(BusID) then
      SetStatus('Bound ' + BusID + '. Device is now exportable.')
    else
      SetStatus('Bind failed: ' + FEngine.LastError, True);
    RefreshLocalDevices;
  end;
end;

procedure TfrmMain.lvRemoteDblClick(Sender: TObject);
begin
  btnAttachClick(Sender);
end;

{ ── Internals ────────────────────────────────────────────────────────────── }

procedure TfrmMain.PopulateListView(LV: TListView; const Devices: TDeviceList);
var
  Dev : TUSBDevice;
  Item: TListItem;
begin
  LV.Items.BeginUpdate;
  try
    LV.Items.Clear;
    for Dev in Devices do
    begin
      Item := LV.Items.Add;
      Item.Caption := Dev.BusID;
      Item.SubItems.Add(Dev.VendorID + ':' + Dev.ProductID);
      Item.SubItems.Add(Dev.Description);

      // Highlight MediaTek devices in blue
      if SameText(Dev.VendorID, '0e8d') then
        Item.StateIndex := 1
      else
        Item.StateIndex := 0;
    end;
  finally
    LV.Items.EndUpdate;
  end;
end;

procedure TfrmMain.RefreshLocalDevices;
var
  Devices: TDeviceList;
begin
  Devices := FEngine.ListLocal;
  PopulateListView(lvLocal, Devices);
  lblLocal.Caption := Format('Local USB Devices  (%d found)', [Length(Devices)]);
end;

procedure TfrmMain.RefreshRemoteDevices;
var
  Devices: TDeviceList;
begin
  SetStatus('Querying ' + edtHost.Text + ' …');
  Devices := FEngine.ListRemote(edtHost.Text);
  PopulateListView(lvRemote, Devices);
  if FEngine.LastError <> '' then
    SetStatus(FEngine.LastError, True)
  else
    SetStatus(Format('Remote: %d device(s) found on %s.',
                     [Length(Devices), edtHost.Text]));
end;

procedure TfrmMain.UpdateServerButton;
begin
  if FEngine.IsServerRunning then
  begin
    btnServer.Caption := 'Stop Server';
    StatusBar1.Panels[1].Text := 'Server: RUNNING';
  end
  else
  begin
    btnServer.Caption := 'Start Server';
    StatusBar1.Panels[1].Text := 'Server: stopped';
  end;
end;

procedure TfrmMain.SetStatus(const Msg: string; IsError: Boolean = False);
begin
  StatusBar1.Panels[0].Text := Msg;
  if IsError then
    StatusBar1.Font.Color := clRed
  else
    StatusBar1.Font.Color := clWindowText;
end;

function TfrmMain.SelectedLocalBusID: string;
begin
  Result := '';
  if lvLocal.Selected <> nil then
    Result := lvLocal.Selected.Caption;
end;

function TfrmMain.SelectedRemoteBusID: string;
begin
  Result := '';
  if lvRemote.Selected <> nil then
    Result := lvRemote.Selected.Caption;
end;

end.
