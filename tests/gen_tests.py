import json
def env(app, msg, level="info", provider="app"):
    return json.dumps({"event":{"provider":provider},"fly":{"app":{"instance":"inst-1","name":app,"process_group":"app"},"region":"lhr","zone":"z1"},"host":"h1","log":{"level":level},"message":msg,"timestamp":"2026-12-03T01:02:03.000Z"})
cases = [
 ("structlog_warning_is_warn", env("mediator-mgf", json.dumps({"event":"Timeout in send_message","host":"100.80.0.114","level":"warning","module":"simt_emlite.emlite.emlite_net","timestamp":"2026-12-03T01:02:05Z"})),
  ['.level == "warn"', '.msg == "Timeout in send_message"', '.logger == "simt_emlite.emlite.emlite_net"', '.attr_host == "100.80.0.114"', '.service_name == "mediator-mgf"', '.log_format == "json"', '!exists(.raw)']),
 ("structlog_error", env("mediator-mgf", json.dumps({"event":"rpc timeout (deadline_exceeded)","level":"error","module":"simt_emlite.mediator.grpc.client","meter":"EML1"})),
  ['.level == "error"', '.meter == "EML1"']),
 ("tracing_json_uppercase_level", env("simt-buzz", json.dumps({"message":"access","level":"INFO","target":"buzz_relay::access","outcome":"accepted","kind":20001})),
  ['.level == "info"', '.msg == "access"', '.logger == "buzz_relay::access"', '.outcome == "accepted"', '.kind == 20001']),
 ("slog_logfmt", env("hmce-vbess-mgf", 'time=2026-12-03T01:02:58.007Z level=WARN msg="Controlling BESS" site_power=225.6 bess_soe=255.5'),
  ['.level == "warn"', '.msg == "Controlling BESS"', '.site_power == "225.6"', '.log_format == "logfmt"']),
 ("supercronic_job_line", env("flux-scheduler-mgf", 'time="2026-12-03T01:02:22Z" level=info msg="job succeeded" iteration=34421 job.command="poetry run python main.py" job.position=0 job.schedule="*/5 * * * *"'),
  ['.msg == "job succeeded"', '.job_command == "poetry run python main.py"', '.level == "info"']),
 ("supercronic_wrapping_json_unwrapped", env("simt-syncthing-with-cron", 'time="2026-12-03T01:02:58Z" level=info msg="{\\"module\\": \\"simt_emlite.cli.profile_download\\", \\"meter\\": \\"WLCE.Plot-01.C\\", \\"success\\": false, \\"level\\": \\"error\\", \\"event\\": \\"download failed\\"}" channel=stdout iteration=1 job.command="emop profile"'),
  ['.level == "error"', '.msg == "download failed"', '.meter == "WLCE.Plot-01.C"', '.success == false', '.logger == "simt_emlite.cli.profile_download"', '.job_command == "emop profile"']),
 ("spring_console", env("simt-j-myenergy-mgf", "2026-12-03T01:00:10.445Z ERROR 596 --- [myenergy] [ttable_listener] c.s.m.n.h.CheckPaymentSubmittableHandler : boom"),
  ['.level == "error"', '.logger == "c.s.m.n.h.CheckPaymentSubmittableHandler"', '.msg == "boom"', '.thread == "ttable_listener"']),
 ("nginx_debug_dropped", env("supabase-kong-mgf", "2026/12/03 01:02:50 [debug] 1708#0: *5217558 [lua] init.lua:1035: balancer(): enabled connection keepalive"), None),
 ("nginx_error", env("supabase-kong-mgf", "2026/12/03 01:02:50 [error] 1708#0: *5 upstream timed out"),
  ['.level == "error"', '.msg == "upstream timed out"', '.logger == "nginx"']),
 ("access_5xx_is_error", env("supabase-kong-mgf", '172.16.33.146 - - [03/Dec/2026:01:02:51 +0000] "POST /rest/v1/mg_meter_readings HTTP/1.1" 502 5053 "-" "Go-http-client/2.0"'),
  ['.level == "error"', '.http_status == 502', '.http_path == "/rest/v1/mg_meter_readings"', '.msg == "POST /rest/v1/mg_meter_readings 502"']),
 ("postgrest_access_user", env("supabase-rest-mgf", '127.0.0.1 - besscontroller [03/Dec/2026:01:02:50 +0000] "POST /mg_bess_readings HTTP/1.1" 201 - "" "Go-http-client/2.0"'),
  ['.level == "info"', '.http_user == "besscontroller"', '.http_status == 201']),
 ("text_debug_prefix_dropped", env("emnify-service-mgf", "DEBUG: getConnectivityInfo - Fetching from URL: https://cdn.emnify.net/x"), None),
 ("text_zerolog_console", env("simt-flux-mgf", "01:00:24.948 ERR flux-service·live Modo refresh failed"),
  ['.level == "error"', '.log_format == "text"']),
 ("text_plain_falls_back_to_fly_level", env("mediator-mgf", "[PM05] failed to connect to machine: gave up after 15 attempts", level="error", provider="proxy"),
  ['.level == "error"', '.fly_provider == "proxy"', '.msg == "[PM05] failed to connect to machine: gave up after 15 attempts"']),
 ("ansi_stripped", env("mediator-mgf", "\u001b[33m WARN\u001b[0m can't run hallpass"),
  ['.level == "warn"', '.msg == "WARN can\'t run hallpass"']),
 ("spring_logstash_json_keeps_mdc_event", env("simt-j-myenergy-mgf", json.dumps({"@timestamp":"2026-12-03T01:00:10Z","message":"docuseal webhook: processing failed","logger_name":"c.s.a.DocusealWebhookController","level":"ERROR","event":"docuseal.webhook.unexpected_error","thread_name":"http-nio-1"})),
  ['.level == "error"', '.msg == "docuseal webhook: processing failed"', '.event == "docuseal.webhook.unexpected_error"', '.logger == "c.s.a.DocusealWebhookController"', '.log_format == "json"']),
 ("gotrue_json_warning", env("supabase-auth-mgf", json.dumps({"component":"api","level":"warning","msg":"Request received external host","time":"2026-12-06T03:57:56Z"})),
  ['.level == "warn"', '.msg == "Request received external host"', '.component == "api"', '!exists(.time)']),
 ("fly_timestamp_used", env("mediator-mgf", json.dumps({"event":"x","level":"info"})),
  ['.timestamp == t\'2026-12-03T01:02:03Z\'']),
 ("emoji_cross_is_error", env("emnify-service-mgf", "❌ Error processing HMCE.Plot-50.C: Missing required S3 parameters"),
  ['.level == "error"', '.log_format == "text"']),
 ("supercronic_json_drops_inner_timestamp", env("simt-syncthing-with-cron", 'time="2026-12-06T00:04:01Z" level=info msg="{\\"module\\": \\"m\\", \\"timestamp\\": \\"2026-12-06T00:04:01Z\\", \\"event\\": \\"e\\"}" job.command="x"'),
  ['.msg == "e"', '!exists(.attr_timestamp)', '!exists(.timestamp_inner)']),
 ("microsocks_text_is_info", env("emnify-gateway-mgf", "client[5] fdaa:1b:d2fd::2: connected to 100.80.0.105:8080"),
  ['.level == "info"', '.log_format == "text"']),
 ("reserved_key_not_clobbered", env("simt-scheduler-mgf", json.dumps({"message":"job succeeded","level":"info","service_name":"evil","command":"x"})),
  ['.service_name == "simt-scheduler-mgf"', '.attr_service_name == "evil"', '.command == "x"']),
]
out=[]
for name, line, asserts in cases:
    t=[f'[[tests]]\nname = "{name}"']
    if asserts is None: t.append('no_outputs_from = ["normalise"]')
    t.append('  [[tests.inputs]]\n  insert_at = "fly_envelope"\n  type = "log"')
    t.append('  log_fields.message = ' + json.dumps(line))
    t.append('  log_fields.timestamp = "2026-12-03T01:02:03.100Z"')
    if asserts:
        src="\n".join(f'assert!({a}, {json.dumps(a)})' for a in asserts)
        t.append("  [[tests.outputs]]\n  extract_from = \"normalise\"\n    [[tests.outputs.conditions]]\n    type = \"vrl\"\n    source = '''\n" + src + "\n'''")
    out.append("\n".join(t))
out.append('''[[tests]]
name = "self_logs_aborted"
no_outputs_from = ["fly_envelope"]
  [[tests.inputs]]
  insert_at = "fly_envelope"
  type = "log"
  log_fields.message = ''' + json.dumps(env("fly-log-shipper-mgf","vector has started")))
open("tests/vector-tests.toml","w").write("# Generated by tests/gen_tests.py - do not edit by hand. One case per log shape seen in Loki (Dec 2026).\n\n" + "\n\n".join(out)+"\n")
