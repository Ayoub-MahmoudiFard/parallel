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

router = APIRouter(prefix="/process/naming_a_process", tags=["Naming a process"])

output_list = []

def myFunc():
    name = multiprocessing.current_process().name
    log (f"Starting process name = %s \n" %name)
    time.sleep(2)
    log (f"Exiting process name = %s \n" %name)


def one_senario():

    for i in range(6):
        process_with_name = multiprocessing.Process(name='myFunc process', target=myFunc)
        process_with_default_name = multiprocessing.Process(target=myFunc)

        process_with_name.start()
        process_with_default_name.start()
        
        process_with_name.join()
        process_with_default_name.join()


def second_senario():
    
    processes = []
    for i in range(6):
        process_with_name = multiprocessing.Process(name='myFunc process', target=myFunc)
        process_with_default_name = multiprocessing.Process(target=myFunc)
        
        processes.append(process_with_name)
        processes.append(process_with_default_name)

        process_with_name.start()
        process_with_default_name.start()
    
    for process in processes:
        process.join()

### سناریو 3
def worker(role):

    process = multiprocessing.current_process()

    log(f"{process.name} شروع به کار کرد.")

    time.sleep(random.randint(1,3))

    log(f"{process.name} وظیفه {role} را انجام داد.")

    log(f"{process.name} پایان یافت.")

def third_senario():

    roles = [

        "File Downloader",
        "Image Processor",
        "Email Sender",
        "Report Generator"

    ]

    processes = []

    for role in roles:

        p = multiprocessing.Process(

            name=role,
            target=worker,
            args=(role,)

        )

        processes.append(p)

        p.start()

    for p in processes:

        p.join()


@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    if scenario == '1':
        senario_name = "نام گذاری پردازش ها در processing"
        html_file_name = "process_naming_a_process_1.html"

        one_senario()

    if scenario == '2':
        senario_name = "نام گذاری پردازش ها و اجرا به صورت همزمان در processing"
        html_file_name = "process_naming_a_process_2.html"

        second_senario()

    # سناریو 3
    # تعریف پروسس ها بر اساس نقش آنها
    elif scenario == "3":

        senario_name = "نام‌گذاری Process بر اساس وظیفه"

        html_file_name = "process_naming_a_process_1.html"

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