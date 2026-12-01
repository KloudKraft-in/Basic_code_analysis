"""Writes the Lab 2 .NET logs and Windows event exports (hand-built, aligned to the C# source line numbers)."""
import os, sys
OUT = sys.argv[1]
os.makedirs(OUT + "/logs", exist_ok=True); os.makedirs(OUT + "/events", exist_ok=True)
SRC = r"C:\build\retail-payments\src\Retail.Payments"
I = "      "          # logger message indent
F = "         "       # frame indent inside a logger entry

def w(path, text):
    with open(OUT + "/" + path, "w", newline="\n") as f:
        f.write(text.lstrip("\n"))

START_FRAMES = [
    "at Microsoft.Extensions.Options.OptionsFactory`1.Create(String name)",
    "at Microsoft.Extensions.Options.UnnamedOptionsManager`1.get_Value()",
    "at Microsoft.Extensions.DependencyInjection.OptionsBuilderExtensions.<>c__DisplayClass0_1`1.<ValidateOnStart>b__1()",
    "at Microsoft.Extensions.Options.StartupValidator.Validate()",
    "at Microsoft.Extensions.Hosting.Internal.Host.StartAsync(CancellationToken cancellationToken)",
]
OPT_MSG = ("Microsoft.Extensions.Options.OptionsValidationException: DataAnnotation validation failed for "
           "'PaymentGatewayOptions' members: 'BaseUrl' with the error: 'The BaseUrl field is required.'.")
MAIN_TAIL = [
    "at Microsoft.Extensions.Hosting.HostingAbstractionsHostExtensions.RunAsync(IHost host, CancellationToken token)",
    "at Microsoft.Extensions.Hosting.HostingAbstractionsHostExtensions.RunAsync(IHost host, CancellationToken token)",
    "at Microsoft.Extensions.Hosting.HostingAbstractionsHostExtensions.Run(IHost host)",
    "at Microsoft.AspNetCore.Builder.WebApplication.Run(String url)",
    f"at Program.<Main>$(String[] args) in {SRC}\\Program.cs:line 42",
]
w("logs/E3-startup.log", "\n".join([
    "2026-03-12T05:31:09.802Z info: Retail.Payments[0]",
    I + "Retail.Payments 1.4.0 starting with PID 3900 in Production",
    "2026-03-12T05:31:10.115Z fail: Microsoft.Extensions.Hosting.Internal.Host[11]",
    I + "Hosting failed to start",
    I + OPT_MSG,
    *[F + x for x in START_FRAMES],
    "Unhandled exception. " + OPT_MSG,
    *["   " + x for x in START_FRAMES + MAIN_TAIL],
    "",
    "# --- restart after the configuration fix (appsettings.Production.json corrected) ---",
    "2026-03-12T05:38:02.447Z info: Retail.Payments[0]",
    I + "Retail.Payments 1.4.0 starting with PID 6700 in Production",
    "2026-03-12T05:38:02.913Z info: Microsoft.Hosting.Lifetime[14]",
    I + "Now listening on: http://[::]:5080",
    "2026-03-12T05:38:02.915Z info: Microsoft.Hosting.Lifetime[0]",
    I + "Application started. Hosting environment: Production; Content root path: C:\\apps\\retail-payments",
    ""]))

PIPE = [
    "at Microsoft.AspNetCore.Http.RequestDelegateFactory.ExecuteTaskResult[T](Task`1 task, HttpContext httpContext)",
    "at Microsoft.AspNetCore.Http.RequestDelegateFactory.<>c__DisplayClass102_2.<<HandleRequestBodyAndCompileRequestDelegateForJson>b__2>d.MoveNext()",
    "--- End of stack trace from previous location ---",
    "at Microsoft.AspNetCore.Routing.EndpointMiddleware.<Invoke>g__AwaitRequestTask|7_0(Endpoint endpoint, Task requestTask, ILogger logger)",
    "at Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddlewareImpl.<Invoke>g__Awaited|10_0(ExceptionHandlerMiddlewareImpl middleware, HttpContext context, Task task)",
]
EP = f"at Retail.Payments.Endpoints.PaymentEndpoints.AuthorizeAsync(PaymentRequest request, PaymentProcessor processor, CancellationToken ct) in {SRC}\\Endpoints\\PaymentEndpoints.cs:line 17"
w("logs/E1-wallet-authorize.log", "\n".join([
    "2026-03-12T06:12:41.077Z info: Retail.Payments.Services.PaymentProcessor[0]",
    I + "Authorizing ORD-20929 via CARD",
    "2026-03-12T06:12:44.318Z info: Retail.Payments.Services.PaymentProcessor[0]",
    I + "Authorizing ORD-20931 via UPI",
    "2026-03-12T06:12:44.321Z fail: Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddleware[1]",
    I + "An unhandled exception has occurred while executing the request.",
    I + "System.NullReferenceException: Object reference not set to an instance of an object.",
    F + f"at Retail.Payments.Services.PaymentProcessor.AuthorizeAsync(PaymentRequest request, CancellationToken ct) in {SRC}\\Services\\PaymentProcessor.cs:line 27",
    F + EP,
    *[F + x for x in PIPE],
    "2026-03-12T06:12:47.540Z info: Retail.Payments.Services.PaymentProcessor[0]",
    I + "Authorizing ORD-20932 via CARD",
    "2026-03-12T06:12:52.006Z info: Retail.Payments.Services.PaymentProcessor[0]",
    I + "Authorizing ORD-20934 via WALLET",
    "2026-03-12T06:12:52.008Z fail: Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddleware[1]",
    I + "An unhandled exception has occurred while executing the request.",
    I + "System.NullReferenceException: Object reference not set to an instance of an object.",
    F + f"at Retail.Payments.Services.PaymentProcessor.AuthorizeAsync(PaymentRequest request, CancellationToken ct) in {SRC}\\Services\\PaymentProcessor.cs:line 27",
    F + EP,
    *[F + x for x in PIPE],
    ""]))

REFUSED = "No connection could be made because the target machine actively refused it."
w("logs/E2-fraud-check.log", "\n".join([
    "2026-03-12T07:05:19.402Z info: Retail.Payments.Services.PaymentProcessor[0]",
    I + "Authorizing ORD-21007 via CARD",
    "2026-03-12T07:05:21.455Z fail: Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddleware[1]",
    I + "An unhandled exception has occurred while executing the request.",
    I + f"System.Net.Http.HttpRequestException: {REFUSED} (fraud-check.internal:8443)",
    I + f" ---> System.Net.Sockets.SocketException (10061): {REFUSED}",
    F + "at System.Net.Sockets.Socket.AwaitableSocketAsyncEventArgs.ThrowException(SocketError error, CancellationToken cancellationToken)",
    F + "at System.Net.Sockets.Socket.AwaitableSocketAsyncEventArgs.System.Threading.Tasks.Sources.IValueTaskSource.GetResult(Int16 token)",
    F + "at System.Net.Sockets.Socket.<ConnectAsync>g__WaitForConnectWithCancellation|285_0(AwaitableSocketAsyncEventArgs saea, ValueTask connectTask, CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpConnectionPool.ConnectToTcpHostAsync(String host, Int32 port, HttpRequestMessage initialRequest, Boolean async, CancellationToken cancellationToken)",
    F + "--- End of inner exception stack trace ---",
    F + "at System.Net.Http.HttpConnectionPool.ConnectToTcpHostAsync(String host, Int32 port, HttpRequestMessage initialRequest, Boolean async, CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpConnectionPool.ConnectAsync(HttpRequestMessage request, Boolean async, CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpConnectionPool.CreateHttp11ConnectionAsync(HttpRequestMessage request, Boolean async, CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpConnectionPool.AddHttp11ConnectionAsync(QueueItem queueItem)",
    F + "at System.Threading.Tasks.TaskCompletionSourceWithCancellation`1.WaitWithCancellationAsync(CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpConnectionPool.SendWithVersionDetectionAndRetryAsync(HttpRequestMessage request, Boolean async, Boolean doRequestAuth, CancellationToken cancellationToken)",
    F + "at Microsoft.Extensions.Http.Logging.LoggingHttpMessageHandler.<SendCoreAsync>g__Core|5_0(HttpRequestMessage request, Boolean useAsync, CancellationToken cancellationToken)",
    F + "at Microsoft.Extensions.Http.Logging.LoggingScopeHttpMessageHandler.<SendCoreAsync>g__Core|5_0(HttpRequestMessage request, Boolean useAsync, CancellationToken cancellationToken)",
    F + "at System.Net.Http.HttpClient.<SendAsync>g__Core|83_0(HttpRequestMessage request, HttpCompletionOption completionOption, CancellationTokenSource cts, Boolean disposeCts, CancellationTokenSource pendingRequestsCts, CancellationToken originalCancellationToken)",
    F + f"at Retail.Payments.Clients.FraudCheckClient.ScoreAsync(PaymentRequest request, CancellationToken ct) in {SRC}\\Clients\\FraudCheckClient.cs:line 23",
    F + f"at Retail.Payments.Services.PaymentProcessor.AuthorizeAsync(PaymentRequest request, CancellationToken ct) in {SRC}\\Services\\PaymentProcessor.cs:line 29",
    F + EP,
    *[F + x for x in PIPE],
    ""]))

SETTLE = [
    "at System.Linq.ThrowHelper.ThrowNoElementsException()",
    "at System.Linq.Enumerable.Min[TSource,TResult](IEnumerable`1 source, Func`2 selector)",
    f"at Retail.Payments.Workers.SettlementWorker.OnSettlementTick() in {SRC}\\Workers\\SettlementWorker.cs:line 32",
    "at System.Threading.Tasks.Task.<>c.<ThrowAsync>b__128_1(Object state)",
    "at System.Threading.QueueUserWorkItemCallback.Execute()",
    "at System.Threading.ThreadPoolWorkQueue.Dispatch()",
    "at System.Threading.PortableThreadPool.WorkerThread.WorkerThreadStart()",
]
w("logs/E4-settlement-crash.log", "\n".join([
    "2026-03-12T08:38:02.981Z info: Retail.Payments.Workers.SettlementWorker[0]",
    I + "Settlement tick: batch B-202603120838 has 14 payments",
    "2026-03-12T08:38:03.004Z info: Retail.Payments.Workers.SettlementWorker[0]",
    I + "Settling 48210.50 captured since 03/12/2026 08:09:41 +00:00",
    "2026-03-12T09:08:02.977Z info: Retail.Payments.Workers.SettlementWorker[0]",
    I + "Settlement tick: batch B-202603120908 has 0 payments",
    "Unhandled exception. System.InvalidOperationException: Sequence contains no elements",
    *["   " + x for x in SETTLE],
    ""]))

def ev(time, eid, provider, level, msg_lines):
    out = [f"TimeCreated      : {time}", f"Id               : {eid}", f"ProviderName     : {provider}",
           f"LevelDisplayName : {level}", "Message          : " + msg_lines[0]]
    out += ["                   " + m for m in msg_lines[1:]]
    return "\n".join(out) + "\n\n"

def runtime_1026(exc_line, frames):
    return ["Application: Retail.Payments.exe", "CoreCLR Version: 8.0.1124.51707", ".NET Version: 8.0.11",
            "Description: The process was terminated due to an unhandled exception.",
            "Exception Info: " + exc_line] + ["   " + f for f in frames]

def app_error(pid_hex, start):
    return ["Faulting application name: Retail.Payments.exe, version: 1.4.0.0, time stamp: 0x67a0c2d1",
            "Faulting module name: KERNELBASE.dll, version: 10.0.20348.2849, time stamp: 0x2e7d6f4b",
            "Exception code: 0xe0434352", "Fault offset: 0x000000000003fb4c",
            f"Faulting process id: {pid_hex}", f"Faulting application start time: {start}",
            "Faulting application path: C:\\apps\\retail-payments\\Retail.Payments.exe",
            "Faulting module path: C:\\Windows\\System32\\KERNELBASE.dll"]

hdr = ("# Windows Application log export - host PAYAPP-PRD-01 (time zone: India Standard Time, UTC+05:30)\n"
       "# Exported with: Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime='2026-03-12 10:30'} |\n"
       "#   Sort-Object TimeCreated | Format-List @{n='TimeCreated';e={$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')}},Id,ProviderName,LevelDisplayName,Message\n\n")
app = hdr
app += ev("2026-03-12 10:45:12", 16384, "Microsoft-Windows-Security-SPP", "Information",
          ["Successfully scheduled Software Protection service for re-start at 2026-03-13T05:15:12Z. Reason: RulesEngine."])
app += ev("2026-03-12 11:01:10", 1026, ".NET Runtime", "Error",
          runtime_1026(OPT_MSG, START_FRAMES + MAIN_TAIL[:-1] + [f"at Program.<Main>$(System.String[]) in {SRC}\\Program.cs:line 42"]))
app += ev("2026-03-12 11:01:10", 1000, "Application Error", "Error", app_error("0xf3c", "0x01da9441d7a3c6e2"))
app += ev("2026-03-12 12:20:31", 1033, "MsiInstaller", "Information",
          ["Windows Installer installed the product. Product Name: Microsoft Monitoring Agent. Product Version: 10.20.18069.0. Installation success or error status: 0."])
app += ev("2026-03-12 14:38:03", 1026, ".NET Runtime", "Error",
          runtime_1026("System.InvalidOperationException: Sequence contains no elements",
                       [s.replace("(Object state)", "(System.Object)") for s in SETTLE]))
app += ev("2026-03-12 14:38:03", 1000, "Application Error", "Error", app_error("0x1a2c", "0x01da94429a5f0d11"))
app += ev("2026-03-12 14:38:05", 1001, "Windows Error Reporting", "Information",
          ["Fault bucket , type 0", "Event Name: CLR20r3", "Response: Not available", "Cab Id: 0", "",
           "Problem signature:", "P1: Retail.Payments.exe", "P2: 1.4.0.0", "P4: System.Linq", "P7: ThrowNoElementsException",
           "P9: System.InvalidOperationException"])
w("events/Application-PAYAPP-PRD-01.txt", app)

sysh = hdr.replace("Application log", "System log").replace("LogName='Application'", "LogName='System'")
sl = sysh
sl += ev("2026-03-12 11:01:11", 7034, "Service Control Manager", "Error",
         ["The Retail Payments service terminated unexpectedly.  It has done this 1 time(s)."])
sl += ev("2026-03-12 11:08:02", 7036, "Service Control Manager", "Information",
         ["The Retail Payments service entered the running state."])
sl += ev("2026-03-12 13:00:00", 6013, "EventLog", "Information",
         ["The system uptime is 1209614 seconds."])
sl += ev("2026-03-12 14:38:04", 7034, "Service Control Manager", "Error",
         ["The Retail Payments service terminated unexpectedly.  It has done this 2 time(s)."])
sl += ev("2026-03-12 14:38:04", 7031, "Service Control Manager", "Error",
         ["The Retail Payments service terminated unexpectedly.  It has done this 2 time(s).  The following corrective action will be taken in 60000 milliseconds: Restart the service."])
w("events/System-PAYAPP-PRD-01.txt", sl)
print("ok")
