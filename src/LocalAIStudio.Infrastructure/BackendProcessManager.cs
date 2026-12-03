using System.Diagnostics;
using System.Text;

namespace LocalAIStudio.Infrastructure;

public sealed class BackendProcessManager : IDisposable
{
    private Process? _process;
    private readonly Uri _baseUri;
    private readonly string _workingDirectory;
    private readonly string _dataDirectory;

    public BackendProcessManager(Uri baseUri, string workingDirectory, string dataDirectory)
    {
        _baseUri = baseUri;
        _workingDirectory = workingDirectory;
        _dataDirectory = dataDirectory;
    }

    public Uri BaseUri => _baseUri;

    public async Task StartAsync()
    {
        Directory.CreateDirectory(_dataDirectory);
        var startInfo = new ProcessStartInfo
        {
            FileName = "python",
            Arguments = "-m uvicorn app.main:app --host 127.0.0.1 --port 8765 --log-level info",
            WorkingDirectory = _workingDirectory,
            UseShellExecute = false,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            CreateNoWindow = true,
        };
        startInfo.Environment["LOCAL_AI_STUDIO_DATA"] = _dataDirectory;
        _process = Process.Start(startInfo);
        if (_process is null)
        {
            throw new InvalidOperationException("Could not start the local Python backend.");
        }

        using var client = new HttpClient { Timeout = TimeSpan.FromMilliseconds(500) };
        for (var attempt = 0; attempt < 40; attempt++)
        {
            if (_process.HasExited)
            {
                var error = await _process.StandardError.ReadToEndAsync();
                throw new InvalidOperationException($"Backend exited unexpectedly: {error}");
            }
            try
            {
                var response = await client.GetAsync(new Uri(_baseUri, "/api/system/health"));
                if (response.IsSuccessStatusCode)
                {
                    return;
                }
            }
            catch
            {
                // Backend may still be starting.
            }
            await Task.Delay(250);
        }
        throw new TimeoutException("Backend health check timed out.");
    }

    public void Dispose()
    {
        if (_process is null || _process.HasExited)
        {
            return;
        }
        try
        {
            _process.Kill(true);
            _process.WaitForExit(5000);
        }
        catch
        {
            // The process is already exiting or unavailable.
        }
    }
}
