object frmMain: TfrmMain
  Left = 0
  Top = 0
  Caption = 'USB/IP Manager'
  ClientHeight = 540
  ClientWidth = 900
  Color = clWhite
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -13
  Font.Name = 'Segoe UI'
  Font.Style = []
  OnClose = FormClose
  OnCreate = FormCreate
  OnDestroy = FormDestroy
  TextHeight = 17
  object ToolBar1: TToolBar
    Left = 0
    Top = 0
    Width = 900
    Height = 34
    ButtonHeight = 30
    ButtonWidth = 100
    Caption = 'ToolBar1'
    ShowCaptions = True
    TabOrder = 0
    object btnRefresh: TToolButton
      Left = 0
      Top = 0
      Caption = 'Refresh'
      OnClick = btnRefreshClick
    end
    object btnSep1: TToolButton
      Left = 100
      Top = 0
      Width = 8
      Caption = 'btnSep1'
      Style = tbsSeparator
    end
    object btnAttach: TToolButton
      Left = 108
      Top = 0
      Caption = 'Attach'
      OnClick = btnAttachClick
    end
    object btnDetach: TToolButton
      Left = 208
      Top = 0
      Caption = 'Detach'
      OnClick = btnDetachClick
    end
    object btnSep2: TToolButton
      Left = 308
      Top = 0
      Width = 8
      Caption = 'btnSep2'
      Style = tbsSeparator
    end
    object btnServer: TToolButton
      Left = 316
      Top = 0
      Caption = 'Start Server'
      OnClick = btnServerClick
    end
    object btnSep3: TToolButton
      Left = 416
      Top = 0
      Width = 8
      Caption = 'btnSep3'
      Style = tbsSeparator
    end
    object btnSettings: TToolButton
      Left = 424
      Top = 0
      Caption = 'Settings'
      OnClick = btnSettingsClick
    end
  end
  object pnlMain: TPanel
    Left = 0
    Top = 34
    Width = 900
    Height = 480
    Align = alClient
    BevelOuter = bvNone
    TabOrder = 1
    object splitter: TSplitter
      Left = 360
      Top = 0
      Height = 480
      ExplicitHeight = 502
    end
    object pnlLeft: TPanel
      Left = 0
      Top = 0
      Width = 360
      Height = 480
      Align = alLeft
      BevelOuter = bvNone
      TabOrder = 0
      object lblLocal: TLabel
        Left = 6
        Top = 6
        Width = 130
        Height = 17
        Caption = 'Local USB Devices'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clNavy
        Font.Height = -13
        Font.Name = 'Segoe UI'
        Font.Style = [fsBold]
        ParentFont = False
      end
      object lvLocal: TListView
        Left = 0
        Top = 28
        Width = 360
        Height = 452
        Align = alBottom
        Anchors = [akLeft, akTop, akRight, akBottom]
        Columns = <>
        GridLines = True
        HideSelection = False
        ReadOnly = True
        RowSelect = True
        TabOrder = 0
        ViewStyle = vsReport
        OnDblClick = lvLocalDblClick
      end
    end
    object pnlRight: TPanel
      Left = 363
      Top = 0
      Width = 537
      Height = 480
      Align = alClient
      BevelOuter = bvNone
      TabOrder = 1
      object pnlHost: TPanel
        Left = 0
        Top = 0
        Width = 537
        Height = 34
        Align = alTop
        BevelOuter = bvNone
        TabOrder = 0
        object lblHost: TLabel
          Left = 6
          Top = 8
          Width = 82
          Height = 17
          Caption = 'Remote Host:'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clNavy
          Font.Height = -13
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentFont = False
        end
        object edtHost: TEdit
          Left = 95
          Top = 5
          Width = 260
          Height = 25
          TabOrder = 0
          Text = ''
        end
        object btnListRemote: TButton
          Left = 362
          Top = 4
          Width = 90
          Height = 27
          Caption = 'List Devices'
          TabOrder = 1
          OnClick = btnListRemoteClick
        end
      end
      object lvRemote: TListView
        Left = 0
        Top = 34
        Width = 537
        Height = 446
        Align = alClient
        Columns = <>
        GridLines = True
        HideSelection = False
        ReadOnly = True
        RowSelect = True
        TabOrder = 1
        ViewStyle = vsReport
        OnDblClick = lvRemoteDblClick
      end
    end
  end
  object StatusBar1: TStatusBar
    Left = 0
    Top = 514
    Width = 900
    Height = 26
    Panels = <
      item
        Text = 'Ready'
        Width = 600
      end
      item
        Text = 'Server: stopped'
        Width = 200
      end>
  end
  object tmrHotPlug: TTimer
    Enabled = False
    Interval = 1000
    OnTimer = tmrHotPlugTimer
    Left = 840
    Top = 490
  end
end
