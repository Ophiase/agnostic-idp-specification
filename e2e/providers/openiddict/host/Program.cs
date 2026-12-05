using Agnids.Host;
using Microsoft.AspNetCore;
using Microsoft.AspNetCore.Authentication;
using Microsoft.EntityFrameworkCore;
using OpenIddict.Abstractions;
using OpenIddict.Server.AspNetCore;

var builder = WebApplication.CreateBuilder(args);
var seed = Seed.Read(builder.Configuration["SEED_PATH"]!);
const string Scheme = OpenIddictServerAspNetCoreDefaults.AuthenticationScheme;

builder.Services.AddSingleton(seed);
builder.Services.AddSingleton<DevUsers>();
builder.Services.AddScoped<StandardToken>();
builder.Services.AddDbContext<DbContext>(options => options.UseInMemoryDatabase("agnids").UseOpenIddict());
builder.Services.AddOpenIddict()
    .AddCore(options => options.UseEntityFrameworkCore().UseDbContext<DbContext>())
    .AddServer(options =>
    {
        options.SetIssuer(new Uri(builder.Configuration["ISSUER"]!));
        options.SetTokenEndpointUris("connect/token").SetAuthorizationEndpointUris("connect/authorize");
        options.AllowClientCredentialsFlow().AllowAuthorizationCodeFlow().AllowRefreshTokenFlow();
        options.RequireProofKeyForCodeExchange();
        options.AddEphemeralEncryptionKey().AddEphemeralSigningKey().DisableAccessTokenEncryption();
        options.UseAspNetCore()
            .EnableTokenEndpointPassthrough()
            .EnableAuthorizationEndpointPassthrough()
            .DisableTransportSecurityRequirement();
    });

var app = builder.Build();
using (var scope = app.Services.CreateScope())
{
    await seed.ImportAsync(
        scope.ServiceProvider.GetRequiredService<IOpenIddictScopeManager>(),
        scope.ServiceProvider.GetRequiredService<IOpenIddictApplicationManager>(),
        builder.Configuration["CLIENT_SECRET"]!);
}

app.MapPost("dev/users", (DevUser user, DevUsers users) =>
{
    users.Add(user);
    return Results.NoContent();
});

app.MapGet("connect/authorize", async (HttpContext http, DevUsers users, StandardToken token) =>
{
    var request = http.GetOpenIddictServerRequest()!;
    if (users.Find(request.LoginHint) is not { } user)
    {
        return Results.Forbid(authenticationSchemes: [Scheme]);
    }
    return Results.SignIn(await token.ForUserAsync(user, request.GetScopes()), authenticationScheme: Scheme);
});

app.MapPost("connect/token", async (HttpContext http, StandardToken token) =>
{
    var request = http.GetOpenIddictServerRequest()!;
    if (request.IsClientCredentialsGrantType())
    {
        var principal = await token.ForMachineAsync(request.ClientId!, request.GetScopes());
        return Results.SignIn(principal, authenticationScheme: Scheme);
    }
    var granted = await http.AuthenticateAsync(Scheme);
    return Results.SignIn(StandardToken.Reissued(granted.Principal!), authenticationScheme: Scheme);
});

app.Run();
