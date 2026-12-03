using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;

namespace LocalAIStudio.Infrastructure;

public sealed class BackendApiClient : IDisposable
{
    private readonly HttpClient _http;
    private readonly string _token;

    public BackendApiClient(Uri baseUri, string token)
    {
        _token = token;
        _http = new HttpClient { BaseAddress = baseUri, Timeout = TimeSpan.FromSeconds(30) };
        _http.DefaultRequestHeaders.Add("X-Local-AI-Token", token);
    }

    public async Task<string> GetAsync(string path)
    {
        using var response = await _http.GetAsync(path);
        var body = await response.Content.ReadAsStringAsync();
        if (!response.IsSuccessStatusCode)
        {
            throw new InvalidOperationException($"{(int)response.StatusCode}: {body}");
        }
        return body;
    }

    public async Task<string> PostAsync(string path, object? body = null)
    {
        using var response = body is null
            ? await _http.PostAsync(path, null)
            : await _http.PostAsJsonAsync(path, body);
        var responseBody = await response.Content.ReadAsStringAsync();
        if (!response.IsSuccessStatusCode)
        {
            throw new InvalidOperationException($"{(int)response.StatusCode}: {responseBody}");
        }
        return responseBody;
    }

    public void Dispose() => _http.Dispose();
}
