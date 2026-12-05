using System.Collections.Concurrent;

namespace Agnids.Host;

public sealed record DevUser(
    string Username,
    Dictionary<string, string[]> Roles,
    Dictionary<string, string> Claims);

public sealed class DevUsers
{
    private readonly ConcurrentDictionary<string, DevUser> _users = new();

    public void Add(DevUser user) => _users[user.Username] = user;

    public DevUser? Find(string? username) =>
        username is not null && _users.TryGetValue(username, out var user) ? user : null;
}
