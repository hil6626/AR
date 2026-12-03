using System.ComponentModel;
using System.IO;
using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Windows;
using Microsoft.Win32;
using LocalAIStudio.Infrastructure;

namespace LocalAIStudio.GUI;

public partial class MainWindow : Window, INotifyPropertyChanged
{
    private readonly BackendProcessManager _processManager;
    private BackendApiClient? _api;
    private string _selectedFile = "";
    private string _prompt = "Analyze this authorized file and explain the supported safe workflow.";
    private string _responseText = "";
    private string _tasksText = "";
    private string _modelsText = "";
    private string _systemText = "";
    private string _statusText = "Starting local backend...";
    private int _providerIndex;

    public event PropertyChangedEventHandler? PropertyChanged;

    public string SelectedFile { get => _selectedFile; set => SetProperty(ref _selectedFile, value); }
    public string Prompt { get => _prompt; set => SetProperty(ref _prompt, value); }
    public string ResponseText { get => _responseText; set => SetProperty(ref _responseText, value); }
    public string TasksText { get => _tasksText; set => SetProperty(ref _tasksText, value); }
    public string ModelsText { get => _modelsText; set => SetProperty(ref _modelsText, value); }
    public string SystemText { get => _systemText; set => SetProperty(ref _systemText, value); }
    public string StatusText { get => _statusText; set => SetProperty(ref _statusText, value); }
    public int ProviderIndex { get => _providerIndex; set => SetProperty(ref _providerIndex, value); }

    public MainWindow()
    {
        InitializeComponent();
        DataContext = this;
        var appDirectory = AppContext.BaseDirectory;
        var devBackend = Path.GetFullPath(Path.Combine(appDirectory, "..", "..", "..", "..", "..", "backend"));
        var backendDirectory = Directory.Exists(devBackend) ? devBackend : Path.Combine(appDirectory, "backend");
        var dataDirectory = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "Local AI Studio");
        _processManager = new BackendProcessManager(
            new Uri("http://127.0.0.1:8765"),
            backendDirectory,
            dataDirectory);
        Closing += (_, _) => _processManager.Dispose();
        Loaded += (_, _) => _ = InitializeAsync();
    }

    private async Task InitializeAsync()
    {
        try
        {
            await _processManager.StartAsync();
            var tokenPath = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Local AI Studio",
                "backend.token");
            var token = await File.ReadAllTextAsync(tokenPath);
            _api = new BackendApiClient(_processManager.BaseUri, token.Trim());
            StatusText = "Local backend ready";
            await RefreshAsync();
        }
        catch (Exception error)
        {
            StatusText = "Backend unavailable";
            ResponseText = error.Message;
        }
    }

    private async Task RefreshAsync()
    {
        if (_api is null)
        {
            return;
        }
        SystemText = FormatJson(await _api.GetAsync("/api/system/status"));
        TasksText = FormatJson(await _api.GetAsync("/api/tasks"));
        ModelsText = FormatJson(await _api.GetAsync("/api/models"));
    }

    private void ChooseFile_Click(object sender, RoutedEventArgs e)
    {
        var dialog = new OpenFileDialog
        {
            Filter = "Images and videos|*.jpg;*.jpeg;*.png;*.bmp;*.webp;*.mp4;*.mov;*.avi;*.mkv",
            Multiselect = false,
        };
        if (dialog.ShowDialog() == true)
        {
            SelectedFile = dialog.FileName;
        }
    }

    private async void Plan_Click(object sender, RoutedEventArgs e)
    {
        if (_api is null)
        {
            ResponseText = "Backend is unavailable.";
            return;
        }
        try
        {
            var body = new
            {
                prompt = Prompt,
                input_files = string.IsNullOrWhiteSpace(SelectedFile) ? Array.Empty<string>() : new[] { SelectedFile },
            };
            ResponseText = FormatJson(await _api.PostAsync("/api/workflows/plan", body));
        }
        catch (Exception error)
        {
            ResponseText = error.Message;
        }
    }

    private async void CreateTask_Click(object sender, RoutedEventArgs e)
    {
        if (_api is null)
        {
            ResponseText = "Backend is unavailable.";
            return;
        }
        if (string.IsNullOrWhiteSpace(SelectedFile))
        {
            ResponseText = "Choose an authorized image or video before creating a task.";
            return;
        }
        try
        {
            var provider = ProviderIndex == 1 ? "cloud" : "local";
            var body = new
            {
                task_type = "workflow",
                provider,
                engine = (string?)null,
                input_files = new[] { SelectedFile },
                model_id = (string?)null,
                parameters = new { prompt = Prompt },
            };
            ResponseText = FormatJson(await _api.PostAsync("/api/tasks", body));
            TasksText = FormatJson(await _api.GetAsync("/api/tasks"));
        }
        catch (Exception error)
        {
            ResponseText = error.Message;
        }
    }

    private async void Refresh_Click(object sender, RoutedEventArgs e) => await RefreshAsync();

    private async void RefreshTasks_Click(object sender, RoutedEventArgs e)
    {
        if (_api is not null)
        {
            TasksText = FormatJson(await _api.GetAsync("/api/tasks"));
        }
    }

    private async void RefreshModels_Click(object sender, RoutedEventArgs e)
    {
        if (_api is not null)
        {
            ModelsText = FormatJson(await _api.GetAsync("/api/models"));
        }
    }

    private static string FormatJson(string json)
    {
        try
        {
            using var document = JsonDocument.Parse(json);
            return JsonSerializer.Serialize(document.RootElement, new JsonSerializerOptions { WriteIndented = true });
        }
        catch
        {
            return json;
        }
    }

    private void SetProperty<T>(ref T field, T value, [CallerMemberName] string? name = null)
    {
        if (EqualityComparer<T>.Default.Equals(field, value))
        {
            return;
        }
        field = value;
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
    }
}
