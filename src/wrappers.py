import os
import time
import inspect
import functools

from enum import Enum
from typing import Callable
from src.utils import dump_log, read_prior, set_log, set_log_val

#Globals
log = {}
top_func_g: Callable
top_func_n: str = "nil"

#Test class
class T_Tests(Enum):
    TEST_TOP = "_main_test"
    TEST_STEP = "_step_test"

def WTest(desc=None):
    return base_test_setup(test_type=T_Tests.TEST_TOP, desc=desc)


def Wstep(desc=None):
    return base_test_setup(test_type=T_Tests.TEST_STEP, desc=desc)


#Test wrapper setup
def base_test_setup(test_type=T_Tests.TEST_STEP, desc=None):
    def attachable(func):
        filename = os.path.basename(inspect.stack()[1].frame.f_code.co_filename).split('.')[0]
        global top_func_n, top_func_g
        top_func_g: Callable
        top_func_n = f"{func.__name__}"

        match test_type:
            case T_Tests.TEST_STEP:
                top_func_g = read_prior()
                is_wrapped = getattr(top_func_g, "_wrapped_on", None)
                if is_wrapped is None:
                    raise RuntimeError("Top level Test function is not wrapped into Wtest")
            case T_Tests.TEST_TOP:
                setattr(func, "_wrapped_on", 0)


        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            t_error = False
            s_error = False
            global top_func_g, top_func_n
            err: Exception = Exception()

            match test_type:
                case T_Tests.TEST_STEP:
                    set_log(log, top_func_n, desc)
                case T_Tests.TEST_TOP:
                    setattr(func, "_unique_name", top_func_n)
                    set_log(log, top_func_n, filename, desc)

            result = None
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
            except Exception as e:
                match test_type:
                    case T_Tests.TEST_STEP:
                        set_log_val(log, top_func_n, e, is_error=True)
                        t_error = True
                    case T_Tests.TEST_TOP:
                        set_log_val(log, top_func_n, e, step_level=False, is_error=True)
                        s_error = True
                err = e

            time_taken = time.perf_counter() - start
            if test_type == T_Tests.TEST_TOP or t_error or s_error:
                set_log_val(log, top_func_n, step_level=False, time=True)
                dump_log(log, top_func_n)
                del log[top_func_n]
                if t_error or s_error:
                    raise AssertionError(err)
            else:
                set_log_val(log, top_func_n, time_taken, time=True)

            return result
        return wrapper
    return attachable

