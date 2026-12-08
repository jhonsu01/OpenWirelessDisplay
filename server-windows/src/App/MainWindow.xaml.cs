using System;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using OpenWirelessDisplay.Core;

namespace OpenWirelessDisplay;

public partial class MainWindow : Window
{
    private StreamServer? _server;
    private int _clients;
    private bool _initializing = true;

    public MainWindow()
    {
        InitializeComponent();
        LangCombo.ItemsSource = Loc.NativeNames;
        LangCombo.SelectedIndex = Loc.CurrentIndex;
        LangCombo.ToolTip = Loc.T("lang.tooltip");
        ApplyTexts();
        LoadMonitors();
        _initializing = false;
    }

    /// <summary>Aplica todos los textos de la UI en el idioma actual.</summary>
    private void ApplyTexts()
    {
        Title = Loc.T("app.title");
        SubtitleText.Text = Loc.T("app.subtitle");
        LangCombo.ToolTip = Loc.T("lang.tooltip");
        PinHeader.Text = Loc.T("pin.header");
        PinHint.Text = Loc.T("pin.hint");
        StatusHeader.Text = Loc.T("status.header");
        MonitorHeader.Text = Loc.T("monitor.header");
        RefreshButton.Content = Loc.T("btn.refresh");
        VirtualButton.Content = Loc.T("btn.virtual");
        StartButton.Content = Loc.T("btn.start");
        StopButton.Content = Loc.T("btn.stop");
        LogHeader.Text = Loc.T("log.header");
        UpdateStatus();
    }

    private void UpdateStatus()
    {
        bool running = _server != null;
        StatusText.Text = Loc.T(running ? "status.running" : "status.stopped");
        InfoText.Text = running
            ? Loc.T("info.format", MdnsResponder.GetLocalIPv4(), _server!.Port, _clients)
            : Loc.T("info.format", "-", "-", 0);
    }

    private void LangCombo_SelectionChanged(object sender, SelectionChangedEventArgs e)
    {
        if (_initializing || LangCombo.SelectedIndex < 0) return;
        Loc.Set(Loc.Codes[LangCombo.SelectedIndex]);
        ApplyTexts();
        int prev = MonitorCombo.SelectedIndex;
        LoadMonitors();
        if (prev >= 0 && prev < MonitorCombo.Items.Count) MonitorCombo.SelectedIndex = prev;
    }

    private void LoadMonitors()
    {
        var monitors = ScreenCapturer.ListMonitors();
        // Items de texto plano (el indice del combo == indice del monitor).
        MonitorCombo.ItemsSource = monitors.Select(m => m.Label).ToList();
        int sel = 0;
        for (int i = 0; i < monitors.Count; i++)
            if (monitors[i].Primary) { sel = i; break; }
        MonitorCombo.SelectedIndex = monitors.Count > 0 ? sel : -1;
    }

    private void RefreshButton_Click(object sender, RoutedEventArgs e)
    {
        int prev = MonitorCombo.SelectedIndex;
        LoadMonitors();
        if (prev >= 0 && prev < MonitorCombo.Items.Count) MonitorCombo.SelectedIndex = prev;
        OnLog(Loc.T("log.monitors_refreshed"));
    }

    private async void VirtualButton_Click(object sender, RoutedEventArgs e)
    {
        if (!DarkDialog.Show(this, Loc.T("dlg.virtual.title"), Loc.T("dlg.virtual.body"), yesNo: true)) return;

        VirtualButton.IsEnabled = false;
        try
        {
            await VirtualDisplayInstaller.RunAsync(OnLog);
        }
        catch (Exception ex)
        {
            OnLog(Loc.T("log.driver_error", ex.Message));
            OnLog(Loc.T("log.driver_manual"));
            try
            {
                System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                {
                    FileName = VirtualDisplayInstaller.ReleasesPage,
                    UseShellExecute = true
                });
            }
            catch { }
        }
        finally { VirtualButton.IsEnabled = true; }
    }

    private void StartButton_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            int screenIndex = MonitorCombo.SelectedIndex >= 0 ? MonitorCombo.SelectedIndex : 0;
            var server = new StreamServer(Environment.MachineName, screenIndex: screenIndex);
            server.Log += OnLog;
            server.ClientCountChanged += OnClientCountChanged;
            server.PinChanged += OnPinChanged;
            server.Start();
            _server = server;
            _clients = 0;

            PinText.Text = server.CurrentPin;
            StatusDot.Fill = (Brush)FindResource("SuccessBrush");
            UpdateStatus();
            StartButton.IsEnabled = false;
            StopButton.IsEnabled = true;
            MonitorCombo.IsEnabled = false;
        }
        catch (Exception ex)
        {
            OnLog(Loc.T("log.start_error", ex.Message));
            DarkDialog.Show(this, Loc.T("dlg.error.title"), ex.Message, yesNo: false);
        }
    }

    private void StopButton_Click(object sender, RoutedEventArgs e)
    {
        _server?.Stop();
        _server = null;
        _clients = 0;
        StatusDot.Fill = (Brush)FindResource("DangerBrush");
        PinText.Text = "------";
        UpdateStatus();
        StartButton.IsEnabled = true;
        StopButton.IsEnabled = false;
        MonitorCombo.IsEnabled = true;
    }

    private void OnPinChanged(string pin) =>
        Dispatcher.Invoke(() => PinText.Text = pin);

    private void OnClientCountChanged(int count) =>
        Dispatcher.Invoke(() =>
        {
            _clients = count;
            if (_server != null) UpdateStatus();
        });

    private void OnLog(string message) =>
        Dispatcher.Invoke(() =>
        {
            LogBox.AppendText($"[{DateTime.Now:HH:mm:ss}] {message}{Environment.NewLine}");
            LogScroll.ScrollToEnd();
        });

    protected override void OnClosed(EventArgs e)
    {
        _server?.Stop();
        base.OnClosed(e);
    }

    // Barra de titulo oscura (Windows 10/11).
    protected override void OnSourceInitialized(EventArgs e)
    {
        base.OnSourceInitialized(e);
        DarkTitleBar.Apply(this);
    }
}
