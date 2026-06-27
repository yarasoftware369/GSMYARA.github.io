unit SettingsForm;

{
  SettingsForm.pas
  ----------------
  Simple settings dialog to locate usbip.exe and usbipd.exe binaries.
  Downloads link and instructions are shown inline.
}

interface

uses
  Winapi.Windows, Winapi.ShellAPI,
  System.SysUtils, System.Classes,
  Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.FileCtrl;

type
  TfrmSettings = class(TForm)
    pnlTop     : TPanel;
    lblTitle   : TLabel;
    lblInfo    : TLabel;
    lblLink    : TLabel;
    Bevel1     : TBevel;

    grpPaths   : TGroupBox;
    lblUSBIP   : TLabel;
    edtUSBIP   : TEdit;
    btnBrowseUSBIP : TButton;
    lblUSBIPD  : TLabel;
    edtUSBIPD  : TEdit;
    btnBrowseUSBIPD: TButton;

    pnlBottom  : TPanel;
    btnOK      : TButton;
    btnCancel  : TButton;

    procedure FormCreate(Sender: TObject);
    procedure btnBrowseUSBIPClick(Sender: TObject);
    procedure btnBrowseUSBIPDClick(Sender: TObject);
    procedure lblLinkClick(Sender: TObject);
    procedure btnOKClick(Sender: TObject);

  private
    function BrowseForExe(const Title, Current: string): string;
  public
    property USBIPPath : string read GetUSBIPPath  write SetUSBIPPath;
    property USBIPDPath: string read GetUSBIPDPath write SetUSBIPDPath;

  private
    function  GetUSBIPPath : string;
    function  GetUSBIPDPath: string;
    procedure SetUSBIPPath (const V: string);
    procedure SetUSBIPDPath(const V: string);
  end;

var
  frmSettings: TfrmSettings;

implementation

{$R *.dfm}

procedure TfrmSettings.FormCreate(Sender: TObject);
begin
  Caption := 'Settings – USB/IP Manager';
  Width   := 520;
  Height  := 310;
  Position := poOwnerFormCenter;
  BorderStyle := bsDialog;

  { Build controls in code so the DFM stays minimal }
  pnlTop := TPanel.Create(Self);
  pnlTop.Parent := Self;
  pnlTop.Align  := alTop;
  pnlTop.Height := 80;
  pnlTop.BevelOuter := bvNone;
  pnlTop.Color  := $00F0F4FF;

  lblTitle := TLabel.Create(Self);
  lblTitle.Parent    := pnlTop;
  lblTitle.Caption   := 'USB/IP Binary Locations';
  lblTitle.Font.Size := 11;
  lblTitle.Font.Style:= [fsBold];
  lblTitle.Left := 12; lblTitle.Top := 10;

  lblInfo := TLabel.Create(Self);
  lblInfo.Parent  := pnlTop;
  lblInfo.Caption :=
    'Point to usbip.exe and usbipd.exe from the usbip-win release package.';
  lblInfo.Left := 12; lblInfo.Top := 36;
  lblInfo.Width := 480;

  lblLink := TLabel.Create(Self);
  lblLink.Parent  := pnlTop;
  lblLink.Caption := 'Download latest release from GitHub';
  lblLink.Font.Color := clBlue;
  lblLink.Font.Style := [fsUnderline];
  lblLink.Cursor := crHandPoint;
  lblLink.Left := 12; lblLink.Top := 56;
  lblLink.OnClick := lblLinkClick;

  Bevel1 := TBevel.Create(Self);
  Bevel1.Parent := Self;
  Bevel1.Align  := alTop;
  Bevel1.Height := 2;
  Bevel1.Style  := bsLowered;

  grpPaths := TGroupBox.Create(Self);
  grpPaths.Parent  := Self;
  grpPaths.Caption := ' Binary Paths ';
  grpPaths.Left    := 12;
  grpPaths.Top     := 92;
  grpPaths.Width   := 484;
  grpPaths.Height  := 120;

  lblUSBIP := TLabel.Create(Self);
  lblUSBIP.Parent  := grpPaths;
  lblUSBIP.Caption := 'usbip.exe:';
  lblUSBIP.Left := 10; lblUSBIP.Top := 24;

  edtUSBIP := TEdit.Create(Self);
  edtUSBIP.Parent := grpPaths;
  edtUSBIP.Left   := 100; edtUSBIP.Top := 21;
  edtUSBIP.Width  := 290;

  btnBrowseUSBIP := TButton.Create(Self);
  btnBrowseUSBIP.Parent   := grpPaths;
  btnBrowseUSBIP.Caption  := '…';
  btnBrowseUSBIP.Left     := 400; btnBrowseUSBIP.Top := 20;
  btnBrowseUSBIP.Width    := 60;
  btnBrowseUSBIP.OnClick  := btnBrowseUSBIPClick;

  lblUSBIPD := TLabel.Create(Self);
  lblUSBIPD.Parent  := grpPaths;
  lblUSBIPD.Caption := 'usbipd.exe:';
  lblUSBIPD.Left := 10; lblUSBIPD.Top := 60;

  edtUSBIPD := TEdit.Create(Self);
  edtUSBIPD.Parent := grpPaths;
  edtUSBIPD.Left   := 100; edtUSBIPD.Top := 57;
  edtUSBIPD.Width  := 290;

  btnBrowseUSBIPD := TButton.Create(Self);
  btnBrowseUSBIPD.Parent   := grpPaths;
  btnBrowseUSBIPD.Caption  := '…';
  btnBrowseUSBIPD.Left     := 400; btnBrowseUSBIPD.Top := 56;
  btnBrowseUSBIPD.Width    := 60;
  btnBrowseUSBIPD.OnClick  := btnBrowseUSBIPDClick;

  pnlBottom := TPanel.Create(Self);
  pnlBottom.Parent := Self;
  pnlBottom.Align  := alBottom;
  pnlBottom.Height := 46;
  pnlBottom.BevelOuter := bvNone;

  btnOK := TButton.Create(Self);
  btnOK.Parent   := pnlBottom;
  btnOK.Caption  := 'OK';
  btnOK.ModalResult := mrOk;
  btnOK.Default  := True;
  btnOK.Left     := 310; btnOK.Top := 10;
  btnOK.Width    := 88;
  btnOK.OnClick  := btnOKClick;

  btnCancel := TButton.Create(Self);
  btnCancel.Parent      := pnlBottom;
  btnCancel.Caption     := 'Cancel';
  btnCancel.ModalResult := mrCancel;
  btnCancel.Cancel      := True;
  btnCancel.Left        := 408; btnCancel.Top := 10;
  btnCancel.Width       := 88;
end;

function TfrmSettings.BrowseForExe(const Title, Current: string): string;
var
  OFD: TOpenDialog;
begin
  Result := '';
  OFD := TOpenDialog.Create(nil);
  try
    OFD.Title       := Title;
    OFD.Filter      := 'Executable files (*.exe)|*.exe|All files (*.*)|*.*';
    OFD.FileName    := Current;
    OFD.InitialDir  := ExtractFilePath(Current);
    OFD.Options     := [ofFileMustExist, ofPathMustExist];
    if OFD.Execute then
      Result := OFD.FileName;
  finally
    OFD.Free;
  end;
end;

procedure TfrmSettings.btnBrowseUSBIPClick(Sender: TObject);
var
  Path: string;
begin
  Path := BrowseForExe('Select usbip.exe', edtUSBIP.Text);
  if Path <> '' then edtUSBIP.Text := Path;
end;

procedure TfrmSettings.btnBrowseUSBIPDClick(Sender: TObject);
var
  Path: string;
begin
  Path := BrowseForExe('Select usbipd.exe', edtUSBIPD.Text);
  if Path <> '' then edtUSBIPD.Text := Path;
end;

procedure TfrmSettings.lblLinkClick(Sender: TObject);
begin
  ShellExecute(0, 'open',
    'https://github.com/cezanne/usbip-win/releases', nil, nil, SW_SHOWNORMAL);
end;

procedure TfrmSettings.btnOKClick(Sender: TObject);
begin
  if not FileExists(edtUSBIP.Text) then
  begin
    ShowMessage('usbip.exe not found at: ' + edtUSBIP.Text);
    edtUSBIP.SetFocus;
    ModalResult := mrNone;
    Exit;
  end;
  if not FileExists(edtUSBIPD.Text) then
  begin
    ShowMessage('usbipd.exe not found at: ' + edtUSBIPD.Text);
    edtUSBIPD.SetFocus;
    ModalResult := mrNone;
    Exit;
  end;
end;

function TfrmSettings.GetUSBIPPath : string; begin Result := edtUSBIP.Text;  end;
function TfrmSettings.GetUSBIPDPath: string; begin Result := edtUSBIPD.Text; end;
procedure TfrmSettings.SetUSBIPPath (const V: string); begin edtUSBIP.Text  := V; end;
procedure TfrmSettings.SetUSBIPDPath(const V: string); begin edtUSBIPD.Text := V; end;

end.
