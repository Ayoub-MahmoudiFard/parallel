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

router = APIRouter(prefix="/process/running_processes_in_the_background", tags=["Running processes in the background"])

output_list = []

### سناریو 3
def foo():
    name = multiprocessing.current_process().name

    log (f"Starting %s" %name)
    log (f"---------------------------")
    
    if name == 'background_process' :
        for i in range(0,5):
            
            if multiprocessing.current_process().daemon == False:
                log (f'{name} ---> %d' %i)

            time.sleep(1)
    else:
        for i in range(5,10):
            log (f'{name} ---> %d' %i)
            time.sleep(1)

        log (f"---------------------------")
        log (f"Exiting %s" %name)

def one_senario():

    background_process = multiprocessing.Process(name='background_process', target=foo)
    # فعال سازی اجرا در پس زمینه => target=foo
    background_process.daemon = True

    NO_background_process = multiprocessing.Process(name='NO_background_process',target=foo)
    # اجرای برنامه بدون استفاده از پس زمینه
    NO_background_process.daemon = False

    background_process.start()
    NO_background_process.start()

### سناریو 2
def second_senario():

    background_process = multiprocessing.Process(name='background_process', target=foo)
    # اجرای برنامه بدون استفاده از پس زمینه
    background_process.daemon = False

    NO_background_process = multiprocessing.Process(name='NO_background_process',target=foo)
    # اجرای برنامه بدون استفاده از پس زمینه
    NO_background_process.daemon = False
    
    background_process.start()
    NO_background_process.start()

### تابع سناریو 3
def daemon_worker():

    for i in range(20):

        log(f"Daemon Process ---> {i}")

        time.sleep(1)

    log("Daemon پایان یافت.")

def third_senario():

    daemon_process = multiprocessing.Process(
        name="background_process",
        target=daemon_worker
    )

    # اجرا در پس زمینه
    daemon_process.daemon = True

    daemon_process.start()

    log("Main Process به مدت 3 ثانیه اجرا می‌شود.")

    time.sleep(3)

    log("Main Process پایان یافت.")


@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    # اجرای یک Daemon و یک Process معمولی
    if scenario == '1':
        senario_name = "اجرای پردازش ها در پس زمینه در processing"
        html_file_name = "running_processes_in_the_background_1.html"

        one_senario()

    # سناریو 2
    # اجرای دو Process معمولی
    if scenario == '2':
        senario_name = "نام گذاری پردازش ها و اجرا به صورت همزمان در processing"
        html_file_name = "running_processes_in_the_background_2.html"

        second_senario()

    # سناریو 3
    # پایان یافتن Process اصلی و توقف خودکار Daemon
    elif scenario == "3":

        senario_name = "توقف خودکار Daemon Process"

        html_file_name = "running_processes_in_the_background_1.html"

        third_senario()

    # سناریو 3
    # خاتمه خودکار Daemon Process
    # اگر Process اصلی تمام شود، Daemon نیز بدون اتمام کار متوقف می‌شود.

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