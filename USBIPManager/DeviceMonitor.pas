unit DeviceMonitor;

{
  DeviceMonitor.pas
  -----------------
  Monitors Windows WM_DEVICECHANGE messages to detect USB hot-plug events.

  Usage:
    Monitor := TUSBDeviceMonitor.Create(Handle);
    Monitor.OnDeviceArrival   := HandleArrival;
    Monitor.OnDeviceRemoval   := HandleRemoval;
    ...
    Monitor.Free;

  Works purely through the Win32 message pump — no polling thread required.
  The form must forward WM_DEVICECHANGE to Monitor.ProcessMessage.

  MediaTek / SP Flash Tool devices (VID 0x0E8D) are automatically
  highlighted via the VendorID property on the arrival event.
}

interface

uses
  System.SysUtils, System.Classes,
  Winapi.Windows, Winapi.Messages;

const
  WM_DEVICECHANGE = $0219;

  DBT_DEVICEARRIVAL        = $8000;
  DBT_DEVICEREMOVECOMPLETE = $8004;
  DBT_DEVTYP_DEVICEINTERFACE = $00000005;

  // Well-known USB Vendor IDs
  VID_MEDIATEK  = $0E8D;
  VID_SAMSUNG   = $04E8;
  VID_QUALCOMM  = $05C6;

type
  TGUID_Record = record
    Data1: DWORD;
    Data2: Word;
    Data3: Word;
    Data4: array[0..7] of Byte;
  end;

  TBroadcastDeviceInterface = packed record
    dbcc_size      : DWORD;
    dbcc_devicetype: DWORD;
    dbcc_reserved  : DWORD;
    dbcc_classguid : TGUID_Record;
    dbcc_name      : array[0..255] of WideChar;
  end;
  PBroadcastDeviceInterface = ^TBroadcastDeviceInterface;

  TDeviceEventInfo = record
    DevicePath: string;   // \\?\USB#VID_0E8D&PID_2000#...
    VendorID  : Word;     // 0x0E8D etc.
    ProductID : Word;
    FriendlyName: string;
  end;

  TDeviceEvent = procedure(Sender: TObject; const Info: TDeviceEventInfo) of object;

  TUSBDeviceMonitor = class
  private
    FWindowHandle   : HWND;
    FNotifyHandle   : Pointer;
    FOnArrival      : TDeviceEvent;
    FOnRemoval      : TDeviceEvent;

    procedure RegisterNotification;
    procedure UnregisterNotification;
    function  ParseDevicePath(const Path: string; out VID, PID: Word): Boolean;
  public
    constructor Create(ParentWindow: HWND);
    destructor  Destroy; override;

    { Call this from the form's WndProc / message handler }
    function ProcessMessage(var Msg: TMessage): Boolean;

    property OnDeviceArrival : TDeviceEvent read FOnArrival  write FOnArrival;
    property OnDeviceRemoval : TDeviceEvent read FOnRemoval  write FOnRemoval;
  end;

implementation

uses
  System.StrUtils;

{ GUID for USB devices: {A5DCBF10-6530-11D2-901F-00C04FB951ED} }
const
  GUID_DEVINTERFACE_USB_DEVICE: TGUID = '{A5DCBF10-6530-11D2-901F-00C04FB951ED}';

{ RegisterDeviceNotification prototype }
type
  TRegisterDeviceNotification = function(hRecipient: THandle;
    NotificationFilter: Pointer; Flags: DWORD): Pointer; stdcall;

var
  _RegisterDeviceNotification  : TRegisterDeviceNotification = nil;
  _UnregisterDeviceNotification: function(Handle: Pointer): BOOL; stdcall = nil;

procedure LoadNotifyAPI;
var
  hUser32: HMODULE;
begin
  if Assigned(_RegisterDeviceNotification) then Exit;
  hUser32 := GetModuleHandle('user32.dll');
  if hUser32 <> 0 then
  begin
    _RegisterDeviceNotification   := GetProcAddress(hUser32, 'RegisterDeviceNotificationW');
    _UnregisterDeviceNotification := GetProcAddress(hUser32, 'UnregisterDeviceNotification');
  end;
end;

{ ── TUSBDeviceMonitor ──────────────────────────────────────────────────── }

constructor TUSBDeviceMonitor.Create(ParentWindow: HWND);
begin
  inherited Create;
  FWindowHandle := ParentWindow;
  FNotifyHandle := nil;
  LoadNotifyAPI;
  RegisterNotification;
end;

destructor TUSBDeviceMonitor.Destroy;
begin
  UnregisterNotification;
  inherited;
end;

procedure TUSBDeviceMonitor.RegisterNotification;
var
  Filter: record
    dbcc_size      : DWORD;
    dbcc_devicetype: DWORD;
    dbcc_reserved  : DWORD;
    dbcc_classguid : TGUID;
  end;
const
  DEVICE_NOTIFY_WINDOW_HANDLE = $00000000;
begin
  if not Assigned(_RegisterDeviceNotification) or (FWindowHandle = 0) then Exit;

  Filter.dbcc_size       := SizeOf(Filter);
  Filter.dbcc_devicetype := DBT_DEVTYP_DEVICEINTERFACE;
  Filter.dbcc_reserved   := 0;
  Filter.dbcc_classguid  := GUID_DEVINTERFACE_USB_DEVICE;

  FNotifyHandle := _RegisterDeviceNotification(
    FWindowHandle, @Filter, DEVICE_NOTIFY_WINDOW_HANDLE);
end;

procedure TUSBDeviceMonitor.UnregisterNotification;
begin
  if Assigned(_UnregisterDeviceNotification) and Assigned(FNotifyHandle) then
  begin
    _UnregisterDeviceNotification(FNotifyHandle);
    FNotifyHandle := nil;
  end;
end;

{ Extract VID/PID from a device path like \\?\USB#VID_0E8D&PID_2000#... }
function TUSBDeviceMonitor.ParseDevicePath(const Path: string; out VID, PID: Word): Boolean;
var
  Upper : string;
  pVid  : Integer;
  pPid  : Integer;
  sVid  : string;
  sPid  : string;
begin
  VID := 0; PID := 0;
  Upper := UpperCase(Path);
  pVid  := Pos('VID_', Upper);
  pPid  := Pos('PID_', Upper);
  Result := (pVid > 0) and (pPid > 0);
  if not Result then Exit;

  sVid := Copy(Upper, pVid + 4, 4);
  sPid := Copy(Upper, pPid + 4, 4);
  VID  := StrToIntDef('$' + sVid, 0);
  PID  := StrToIntDef('$' + sPid, 0);
end;

function TUSBDeviceMonitor.ProcessMessage(var Msg: TMessage): Boolean;
var
  pDev : PBroadcastDeviceInterface;
  Info : TDeviceEventInfo;
  VID, PID: Word;
begin
  Result := False;
  if Msg.Msg <> WM_DEVICECHANGE then Exit;
  if (Msg.WParam <> DBT_DEVICEARRIVAL) and
     (Msg.WParam <> DBT_DEVICEREMOVECOMPLETE) then Exit;

  pDev := PBroadcastDeviceInterface(Msg.LParam);
  if pDev = nil then Exit;
  if pDev^.dbcc_devicetype <> DBT_DEVTYP_DEVICEINTERFACE then Exit;

  Info.DevicePath   := string(pDev^.dbcc_name);
  Info.FriendlyName := '';

  ParseDevicePath(Info.DevicePath, VID, PID);
  Info.VendorID  := VID;
  Info.ProductID := PID;

  if Msg.WParam = DBT_DEVICEARRIVAL then
  begin
    if Assigned(FOnArrival) then FOnArrival(Self, Info);
  end
  else
  begin
    if Assigned(FOnRemoval) then FOnRemoval(Self, Info);
  end;

  Result := True;
end;

end.
