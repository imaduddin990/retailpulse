import json, logging
def logger(name: str) -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
        log.addHandler(handler); log.setLevel(logging.INFO)
    return log
def event(log: logging.Logger, action: str, **fields): log.info(json.dumps({"action": action, **fields}, default=str))
