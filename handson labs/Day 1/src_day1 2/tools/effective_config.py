#!/usr/bin/env python3
"""effective_config - show the configuration a service really loads for an environment, and where each value comes from.

    python3 effective_config.py <path-to-retail-orders> order-service   <profile>       e.g. prod | dev | default
    python3 effective_config.py <path-to-retail-orders> payment-service <environment>   e.g. Production | Development
    python3 effective_config.py <path-to-retail-orders> web-frontend    <NODE_ENV>      e.g. production | development

Rules reproduced (simplified):
  Spring Boot   : application.yml, then application-<profile>.yml overrides it
  ASP.NET Core  : appsettings.json, then appsettings.<Environment>.json, then environment variables
                  (taken from deploy/docker-compose.yml when it runs that environment; '__' means ':')
  web-frontend  : config/default.json, then config/<NODE_ENV>.json
"""
import json, os, sys

import yaml

root, service, env = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]


def flatten(d, sep, prefix=""):
    out = {}
    for k, v in (d or {}).items():
        key = f"{prefix}{sep}{k}" if prefix else str(k)
        if isinstance(v, dict):
            out.update(flatten(v, sep, key))
        else:
            out[key] = v
    return out


def layers():
    if service == "order-service":
        base = os.path.join(root, "order-service/src/main/resources")
        for name in ("application.yml", f"application-{env}.yml"):
            p = os.path.join(base, name)
            if os.path.exists(p) and env != "default" or name == "application.yml":
                yield name, flatten(yaml.safe_load(open(p)), ".")
    elif service == "payment-service":
        base = os.path.join(root, "payment-service")
        for name in ("appsettings.json", f"appsettings.{env}.json"):
            p = os.path.join(base, name)
            if os.path.exists(p):
                yield name, flatten(json.load(open(p)), ":")
        compose = yaml.safe_load(open(os.path.join(root, "deploy/docker-compose.yml")))
        envvars = (compose["services"]["payment-service"].get("environment") or {})
        if envvars.get("ASPNETCORE_ENVIRONMENT") == env:      # docker-compose describes this environment
            yield "env (docker-compose)", {k.replace("__", ":"): v for k, v in envvars.items()
                                            if k != "ASPNETCORE_ENVIRONMENT"}
    elif service == "web-frontend":
        base = os.path.join(root, "web-frontend/config")
        for name in ("default.json", f"{env}.json"):
            p = os.path.join(base, name)
            if os.path.exists(p):
                yield name, flatten(json.load(open(p)), ".")
    else:
        sys.exit("service must be order-service, payment-service or web-frontend")


effective, source = {}, {}
for name, values in layers():
    for k, v in values.items():
        effective[k] = v
        source[k] = name
print(f"Effective configuration: {service}  environment/profile = {env}")
for k in sorted(effective):
    print(f"  {k:40s} = {str(effective[k]):60s} <- {source[k]}")
