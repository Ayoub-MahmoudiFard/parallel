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

router = APIRouter(prefix="/process/spawning_a_process", tags=["Spawning a process"])

output_list = []

def myFunc(i):
    log(f'calling myFunc from process n°: %s' %i)

    for j in range (0,i):
        time.sleep(0.5)
        log(f'output from myFunc is :{j} IN PROCESS => "{i}"')

def one_senario():

    for i in range(6):
        process = multiprocessing.Process(target=myFunc, args=(i,))
        process.start()
        process.join()

def second_senario():
    
    processes = []
    for i in range(6):
        process = multiprocessing.Process(target=myFunc, args=(i,))
        processes.append(process)
        process.start()
    
    for process in processes:
        process.join()


global counter
counter = 0

def increase_counter(name):

    global counter

    for _ in range(5):

        counter += 1

        time.sleep(0.5)

    log(f"{name} : counter = {counter}")

def third_senario():

    global counter
    counter = 0
    processes = []

    for i in range(3):

        p = multiprocessing.Process(
            target=increase_counter,
            args=(f"Process-{i+1}",)
        )

        processes.append(p)

        p.start()

    for p in processes:

        p.join()

    log(f"Main Process : counter = {counter}")

@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    # ایجاد فرآیند به صورت متوالی
    if scenario == '1':
        senario_name = "استفاده از multiprocessing به صورت متوالی"
        html_file_name = "process_spawning_a_process_1.html"

        one_senario()

    # سناریو 2
    # اجرای همزمان چند Process
    elif scenario == "2":

        senario_name = "اجرای همزمان چند Process"

        html_file_name = "process_spawning_a_process_2.html"

        second_senario()

    # سناریو 3
    # هر Process حافظه مستقل دارد
    elif scenario == "3":

        senario_name = "استقلال حافظه Processها"

        html_file_name = "process_spawning_a_process_1.html"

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