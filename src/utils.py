import json
import inspect

def read_prior():
    frame_info = inspect.stack()[1]
    frame = frame_info.frame
    temp = frame.f_globals.get(frame_info.function)
    if temp is None:
       raise Exception("Unable to retrieve prior function") 
    return temp

def set_log(log, key, filename, desc, step_level=True):
    if step_level:
        log[key]["steps"].append({"step_title": desc})
        return
    log[key] = {"file_name": filename, "file_code" : filename.split('spec_')[1], "test_title": desc, "steps": []}

def set_log_val(log, key, val, step_level=True, is_error=False, time=False):
    if step_level and time:
        log[key]["time_taken"] = val 
    elif time:
        log[key]["steps"][-1]["time_taken"] = val
    elif step_level and is_error:
        log[key]["steps"][-1]["error"] = str(val)
    elif is_error:
        log[key]["error"] = str(val)
    elif step_level:
        log[key]["steps"][-1]["error"] = str(val)

def dump_log(log, key):
    with open(file="reports/report.jsonl", mode="a+") as f:
        print(json.dumps(log[key]), file=f)
