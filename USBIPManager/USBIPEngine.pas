unit USBIPEngine;

{
  USBIPEngine.pas
  ---------------
  Wrapper around usbip.exe / usbipd.exe command-line tools from:
    https://github.com/cezanne/usbip-win

  Delphi does NOT compile the C kernel drivers (.sys) directly.
  Instead this unit shells out to the pre-built binaries and parses their
  stdout/stderr so the GUI never has to know about processes.

  usbip.exe commands used:
    usbip list -l                        -> list local (exportable) devices
    usbip list -r <host>                 -> list remote devices on <host>
    usbip attach -r <host> -b <busid>   -> attach remote device
    usbip detach -p <port>              -> detach virtual port
    usbip bind   -b <busid>             -> bind local device to stub driver
    usbip unbind -b <busid>             -> unbind local device

  usbipd.exe is started/stopped as a separate process (server mode).
}

interface

uses
  System.SysUtils, System.Classes, System.Generics.Collections,
  Winapi.Windows, Winapi.ShellAPI;

const
  USBIP_DEFAULT_PORT = 3240;

type
  TUSBDevice = record
    BusID   : string;   // e.g. "1-1" or "2-3.4"
    VendorID: string;   // hex 4-digit, e.g. "0e8d"
    ProductID: string;  // hex 4-digit
    Description: string;
    Speed   : string;
    IsAttached: Boolean;
    Port    : Integer;  // virtual port when attached (-1 = not attached)
  end;

  TDeviceList = TArray<TUSBDevice>;

  TUSBIPEngine = class
  private
    FUSBIPPath : string;    // full path to usbip.exe
    FUSBIPDPath: string;    // full path to usbipd.exe
    FServerProc: THandle;   // handle of running usbipd.exe process (0 = not running)
    FLastError : string;

    function  RunCommand(const Cmd: string; out Output: string): Boolean;
    function  ParseLocalList(const Raw: string): TDeviceList;
    function  ParseRemoteList(const Raw: string): TDeviceList;
    function  FindBinary(const Name: string): string;
  public
    constructor Create;
    destructor  Destroy; override;

    { Configuration }
    property USBIPPath : string  read FUSBIPPath  write FUSBIPPath;
    property USBIPDPath: string  read FUSBIPDPath write FUSBIPDPath;
    property LastError : string  read FLastError;

    { Auto-locate usbip.exe / usbipd.exe next to the executable }
    function AutoDetectBinaries: Boolean;

    { Client operations }
    function ListLocal: TDeviceList;
    function ListRemote(const Host: string): TDeviceList;
    function Attach(const Host, BusID: string; out VirtualPort: Integer): Boolean;
    function Detach(Port: Integer): Boolean;

    { Server operations }
    function BindDevice(const BusID: string): Boolean;
    function UnbindDevice(const BusID: string): Boolean;
    function StartServer: Boolean;
    function StopServer: Boolean;
    function IsServerRunning: Boolean;
  end;

implementation

uses
  System.IOUtils;

{ ── helpers ──────────────────────────────────────────────────────────────── }

function TUSBIPEngine.FindBinary(const Name: string): string;
var
  Candidate: string;
begin
  // 1. Same folder as this executable
  Candidate := TPath.Combine(ExtractFilePath(ParamStr(0)), Name);
  if TFile.Exists(Candidate) then Exit(Candidate);

  // 2. System PATH  (let the OS resolve it)
  Result := Name;
end;

{ Runs an external process and captures stdout + stderr. }
function TUSBIPEngine.RunCommand(const Cmd: string; out Output: string): Boolean;
var
  SA       : TSecurityAttributes;
  hReadPipe, hWritePipe: THandle;
  SI       : TStartupInfo;
  PI       : TProcessInformation;
  Buffer   : array[0..4095] of AnsiChar;
  BytesRead: DWORD;
  SB       : TStringBuilder;
begin
  Result := False;
  Output := '';
  FLastError := '';

  SA.nLength              := SizeOf(SA);
  SA.bInheritHandle       := True;
  SA.lpSecurityDescriptor := nil;

  if not CreatePipe(hReadPipe, hWritePipe, @SA, 0) then
  begin
    FLastError := 'CreatePipe failed: ' + SysErrorMessage(GetLastError);
    Exit;
  end;

  SetHandleInformation(hReadPipe, HANDLE_FLAG_INHERIT, 0);

  FillChar(SI, SizeOf(SI), 0);
  SI.cb          := SizeOf(SI);
  SI.dwFlags     := STARTF_USESTDHANDLES or STARTF_USESHOWWINDOW;
  SI.wShowWindow := SW_HIDE;
  SI.hStdOutput  := hWritePipe;
  SI.hStdError   := hWritePipe;

  FillChar(PI, SizeOf(PI), 0);

  if not CreateProcess(nil, PChar(Cmd), nil, nil, True,
                       CREATE_NO_WINDOW, nil, nil, SI, PI) then
  begin
    FLastError := 'CreateProcess failed: ' + SysErrorMessage(GetLastError);
    CloseHandle(hReadPipe);
    CloseHandle(hWritePipe);
    Exit;
  end;

  CloseHandle(hWritePipe);

  SB := TStringBuilder.Create;
  try
    repeat
      if ReadFile(hReadPipe, Buffer, SizeOf(Buffer) - 1, BytesRead, nil) and (BytesRead > 0) then
      begin
        Buffer[BytesRead] := #0;
        SB.Append(string(AnsiString(Buffer)));
      end
      else
        Break;
    until False;

    WaitForSingleObject(PI.hProcess, 5000);
    Output := SB.ToString;
    Result := True;
  finally
    SB.Free;
    CloseHandle(PI.hProcess);
    CloseHandle(PI.hThread);
    CloseHandle(hReadPipe);
  end;
end;

{ ── Constructor / Destructor ────────────────────────────────────────────── }

constructor TUSBIPEngine.Create;
begin
  inherited;
  FServerProc := 0;
  FUSBIPPath  := FindBinary('usbip.exe');
  FUSBIPDPath := FindBinary('usbipd.exe');
end;

destructor TUSBIPEngine.Destroy;
begin
  if IsServerRunning then StopServer;
  inherited;
end;

{ ── Auto-detect ─────────────────────────────────────────────────────────── }

function TUSBIPEngine.AutoDetectBinaries: Boolean;
begin
  FUSBIPPath  := FindBinary('usbip.exe');
  FUSBIPDPath := FindBinary('usbipd.exe');
  Result := TFile.Exists(FUSBIPPath) and TFile.Exists(FUSBIPDPath);
  if not Result then
    FLastError := 'usbip.exe / usbipd.exe not found. '
                + 'Download the latest release from: '
                + 'https://github.com/cezanne/usbip-win/releases';
end;

{ ── Parsing ──────────────────────────────────────────────────────────────── }

{
  usbip list -l  output example:
  - busid 1-1 (0e8d:2000)
    MediaTek Inc. : MT65xx Preloader (0e8d:2000)
  - busid 2-3.1 (046d:c52b)
    Logitech, Inc. : Unifying Receiver (046d:c52b)
}
function TUSBIPEngine.ParseLocalList(const Raw: string): TDeviceList;
var
  Lines : TStringList;
  I     : Integer;
  Line  : string;
  Dev   : TUSBDevice;
  List  : TList<TUSBDevice>;
  p1,p2 : Integer;
begin
  List  := TList<TUSBDevice>.Create;
  Lines := TStringList.Create;
  try
    Lines.Text := Raw;
    FillChar(Dev, SizeOf(Dev), 0);
    Dev.Port := -1;

    for I := 0 to Lines.Count - 1 do
    begin
      Line := Trim(Lines[I]);

      // Line starting with "- busid"
      if Line.StartsWith('- busid ') then
      begin
        // Save previous device if any
        if Dev.BusID <> '' then
          List.Add(Dev);

        FillChar(Dev, SizeOf(Dev), 0);
        Dev.Port := -1;

        // Extract busid: "- busid 1-1 (0e8d:2000)"
        p1 := Pos('busid ', Line) + 6;
        p2 := Pos(' ', Line + ' ', p1);
        Dev.BusID := Copy(Line, p1, p2 - p1);

        // Extract VID:PID from parentheses
        p1 := Pos('(', Line);
        p2 := Pos(')', Line);
        if (p1 > 0) and (p2 > p1) then
        begin
          var VidPid := Copy(Line, p1 + 1, p2 - p1 - 1);
          var Colon  := Pos(':', VidPid);
          if Colon > 0 then
          begin
            Dev.VendorID  := Copy(VidPid, 1, Colon - 1);
            Dev.ProductID := Copy(VidPid, Colon + 1, MaxInt);
          end;
        end;
      end
      else if (Dev.BusID <> '') and (Line <> '') and not Line.StartsWith('Exportable') then
      begin
        // Description line (the indented line after busid line)
        if Dev.Description = '' then
          Dev.Description := Line;
      end;
    end;

    // Don't forget the last device
    if Dev.BusID <> '' then
      List.Add(Dev);

    Result := List.ToArray;
  finally
    List.Free;
    Lines.Free;
  end;
end;

{
  usbip list -r <host>  output example:
  Exportable USB devices
  ======================
   - 1-1: MediaTek Inc. : MT65xx Preloader (0e8d:2000)
          :  /sys/bus/usb/devices/1-1
          : (Defined at Interface level) (00/00/00)
}
function TUSBIPEngine.ParseRemoteList(const Raw: string): TDeviceList;
var
  Lines : TStringList;
  I     : Integer;
  Line  : string;
  Dev   : TUSBDevice;
  List  : TList<TUSBDevice>;
  p1,p2 : Integer;
begin
  List  := TList<TUSBDevice>.Create;
  Lines := TStringList.Create;
  try
    Lines.Text := Raw;
    FillChar(Dev, SizeOf(Dev), 0);
    Dev.Port := -1;

    for I := 0 to Lines.Count - 1 do
    begin
      Line := Trim(Lines[I]);

      if Line.StartsWith('- ') then
      begin
        if Dev.BusID <> '' then List.Add(Dev);
        FillChar(Dev, SizeOf(Dev), 0);
        Dev.Port := -1;

        // "- 1-1: Description (vid:pid)"
        var Colon := Pos(': ', Line);
        if Colon > 0 then
        begin
          Dev.BusID := Trim(Copy(Line, 3, Colon - 3));
          var Rest  := Copy(Line, Colon + 2, MaxInt);

          p1 := Pos('(', Rest);
          p2 := Pos(')', Rest);
          if (p1 > 0) and (p2 > p1) then
          begin
            Dev.Description := Trim(Copy(Rest, 1, p1 - 1));
            var VidPid := Copy(Rest, p1 + 1, p2 - p1 - 1);
            var Col2   := Pos(':', VidPid);
            if Col2 > 0 then
            begin
              Dev.VendorID  := Copy(VidPid, 1, Col2 - 1);
              Dev.ProductID := Copy(VidPid, Col2 + 1, MaxInt);
            end;
          end
          else
            Dev.Description := Rest;
        end;
      end;
    end;

    if Dev.BusID <> '' then List.Add(Dev);
    Result := List.ToArray;
  finally
    List.Free;
    Lines.Free;
  end;
end;

{ ── Public API ──────────────────────────────────────────────────────────── }

function TUSBIPEngine.ListLocal: TDeviceList;
var
  Output: string;
begin
  Result := [];
  if RunCommand(Format('"%s" list -l', [FUSBIPPath]), Output) then
    Result := ParseLocalList(Output)
  else
    FLastError := 'Failed to list local devices. ' + FLastError;
end;

function TUSBIPEngine.ListRemote(const Host: string): TDeviceList;
var
  Output: string;
begin
  Result := [];
  if Host = '' then
  begin
    FLastError := 'No host specified.';
    Exit;
  end;
  if RunCommand(Format('"%s" list -r %s', [FUSBIPPath, Host]), Output) then
    Result := ParseRemoteList(Output)
  else
    FLastError := 'Failed to list remote devices on ' + Host + '. ' + FLastError;
end;

function TUSBIPEngine.Attach(const Host, BusID: string; out VirtualPort: Integer): Boolean;
var
  Output: string;
  p1    : Integer;
begin
  VirtualPort := -1;
  Result := RunCommand(
    Format('"%s" attach -r %s -b %s', [FUSBIPPath, Host, BusID]), Output);

  if Result then
  begin
    // Output usually contains: "successfully attached to port N"
    p1 := Pos('port', LowerCase(Output));
    if p1 > 0 then
      VirtualPort := StrToIntDef(Trim(Copy(Output, p1 + 4, 8)), -1);
  end
  else
    FLastError := 'Attach failed. ' + FLastError;
end;

function TUSBIPEngine.Detach(Port: Integer): Boolean;
var
  Output: string;
begin
  Result := RunCommand(
    Format('"%s" detach -p %d', [FUSBIPPath, Port]), Output);
  if not Result then
    FLastError := 'Detach failed. ' + FLastError;
end;

function TUSBIPEngine.BindDevice(const BusID: string): Boolean;
var
  Output: string;
begin
  Result := RunCommand(
    Format('"%s" bind -b %s', [FUSBIPPath, BusID]), Output);
  if not Result then
    FLastError := 'Bind failed. ' + FLastError;
end;

function TUSBIPEngine.UnbindDevice(const BusID: string): Boolean;
var
  Output: string;
begin
  Result := RunCommand(
    Format('"%s" unbind -b %s', [FUSBIPPath, BusID]), Output);
  if not Result then
    FLastError := 'Unbind failed. ' + FLastError;
end;

function TUSBIPEngine.StartServer: Boolean;
var
  SI: TStartupInfo;
  PI: TProcessInformation;
begin
  Result := False;
  if IsServerRunning then Exit(True);

  FillChar(SI, SizeOf(SI), 0);
  SI.cb          := SizeOf(SI);
  SI.dwFlags     := STARTF_USESHOWWINDOW;
  SI.wShowWindow := SW_HIDE;

  if CreateProcess(nil, PChar(Format('"%s"', [FUSBIPDPath])),
                   nil, nil, False, CREATE_NO_WINDOW, nil, nil, SI, PI) then
  begin
    FServerProc := PI.hProcess;
    CloseHandle(PI.hThread);
    Result := True;
  end
  else
    FLastError := 'Failed to start usbipd: ' + SysErrorMessage(GetLastError);
end;

function TUSBIPEngine.StopServer: Boolean;
begin
  Result := False;
  if FServerProc = 0 then Exit(True);

  Result := TerminateProcess(FServerProc, 0);
  CloseHandle(FServerProc);
  FServerProc := 0;
end;

function TUSBIPEngine.IsServerRunning: Boolean;
var
  ExitCode: DWORD;
begin
  Result := (FServerProc <> 0) and
            GetExitCodeProcess(FServerProc, ExitCode) and
            (ExitCode = STILL_ACTIVE);
end;

end.
