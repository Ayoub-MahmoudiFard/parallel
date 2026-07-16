import multiprocessing

import time
import random

from fastapi import APIRouter
from pathlib import Path
from fastapi.responses import HTMLResponse

# لاگ سیستم #
import sys
import arabic_reshaper
from bidi.algorithm import get_display

sys.stdout.reconfigure(encoding='utf-8')

import logging

def fix_persian(text: str):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

def log(message, level="info"):
    output_list.append(message)

    message = fix_persian(message)

    if level == "error":
        logger.error(message)
    elif level == "warning":
        logger.warning(message)
    else:
        logger.info(message)
        
# پایان لاگ سیستم #

router = APIRouter(prefix="/process/killing_a_process", tags=["Killing a process"])

output_list = []

def foo():
    log (f'Starting function')
    
    for i in range(0,10):
        log (f'-->%d ' %i)
        time.sleep(1)

    log (f'Finished function')


def one_senario():

    p = multiprocessing.Process(target=foo)
    
    log (f'Process before execution: {p}, {p.is_alive()}')
    p.start()
    log (f'Process running: {p}, {p.is_alive()}')

    p.terminate()
    log (f'Process terminated: {p}, {p.is_alive()}')

    p.join()
    log (f'Process joined: {p}, {p.is_alive()}')

    log (f'Process exit code: {p.exitcode}')

def second_senario():
    p = multiprocessing.Process(target=foo)
    
    log (f'Process before execution: {p}, {p.is_alive()}')
    p.start()
    log (f'Process running: {p}, {p.is_alive()}')

    # p.terminate()
    # log (f'Process terminated: {p}, {p.is_alive()}')

    p.join()
    log (f'Process joined: {p}, {p.is_alive()}')

    log (f'Process exit code: {p.exitcode}')

def third_senario():
    p = multiprocessing.Process(target=foo)
    
    log (f'Process before execution: {p}, {p.is_alive()}')
    p.start()
    log (f'Process running: {p}, {p.is_alive()}')

    # کد بررسی شرط
    random_val = random.randint(0, 5)
    log (f"Generated random value: {random_val}")
    try:
        if random_val == 0:
            raise ZeroDivisionError("Random value is zero!")
        
        result = 10 / random_val
        log (f"Division result: {result}")
        
    except ZeroDivisionError:
        log ("Division error occurred! Terminating process...")
        # توقف پردازش در صورت بروز مشکل
        p.terminate()

    

    p.join()
    log (f'Process joined: {p}, {p.is_alive()}')

    log (f'Process exit code: {p.exitcode}')

@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    if scenario == '1':
        senario_name = "Kill Process"
        html_file_name = "killing_a_process_1.html"

        one_senario()

    if scenario == '2':
        senario_name = "No Kill Process"
        html_file_name = "killing_a_process_2.html"

        second_senario()
        
    if scenario == '3':
        senario_name = "کشتن پردازش با بررسی وضعیت خاص"
        html_file_name = "killing_a_process_3.html"

        third_senario()

    end = time.perf_counter()

    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_process"/ html_file_name, "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": senario_name,
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }