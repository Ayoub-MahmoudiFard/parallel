import multiprocessing
from multiprocessing import Barrier, Lock, Process
from time import time
from datetime import datetime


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

router = APIRouter(prefix="/process/synchronizing_processes", tags=["synchronizing processes"])

output_list = []

### توابع سناریو 1
def test_with_barrier(synchronizer, serializer):
    name = multiprocessing.current_process().name
    # جهت همگام سازی پردازش ها استفاده می شود.
    synchronizer.wait()
    now = time.time()

    with serializer:
        log (f"process %s ----> %s" %(name,datetime.fromtimestamp(now)))

def test_without_barrier():
    name = multiprocessing.current_process().name
    now = time.time()
    log (f"process %s ----> %s" %(name ,datetime.fromtimestamp(now)))

### توابع سناریو 2
def worker_with_lock(lock):

    name = multiprocessing.current_process().name

    for i in range(3):

        with lock:

            log(f"{name} وارد بخش بحرانی شد.")
            time.sleep(1)
            log(f"{name} از بخش بحرانی خارج شد.")

        time.sleep(random.random())

def second_senario():

    lock = multiprocessing.Lock()

    processes = []

    for i in range(4):

        p = multiprocessing.Process(
            name=f"Worker-{i+1}",
            target=worker_with_lock,
            args=(lock,)
        )

        processes.append(p)

        p.start()

    for p in processes:

        p.join()

### توابع سناریو 3
def worker_with_event(event):

    name = multiprocessing.current_process().name

    log(f"{name} منتظر شروع عملیات است.")

    #جلوگیری از دسترسی همزمان به بخش بحرانی (Critical Section) 
    # و جلوگیری از Race Condition.
    event.wait()

    log(f"{name} شروع به پردازش کرد.")

    time.sleep(random.randint(1,3))

    log(f"{name} پایان یافت.")
    
def third_senario():

    event = multiprocessing.Event()

    processes = []

    for i in range(4):

        p = multiprocessing.Process(

            name=f"Worker-{i+1}",
            target=worker_with_event,
            args=(event,)

        )

        processes.append(p)

        p.start()

    time.sleep(3)

    log("Process اصلی فرمان شروع را صادر کرد.")

    # ارسال سیگنال
    event.set()

    for p in processes:

        p.join()


@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    # کار کرد سد
    if scenario == '1':
        senario_name = "همگام‌سازی فرایندها"
        html_file_name = "synchronizing_processes_1.html"

        synchronizer = Barrier(2)
        serializer = Lock()

        # دو فرآیند زیر به ارسال synchronizer به عنوان پارامتر، با هم همگام سازی شده اند
        Process(name='p1 - test_with_barrier',target=test_with_barrier,args=(synchronizer,serializer)).start()
        Process(name='p2 - test_with_barrier' ,target=test_with_barrier,args=(synchronizer,serializer)).start()

        Process(name='p3 - test_without_barrier',target=test_without_barrier).start()
        Process(name='p4 - test_without_barrier',target=test_without_barrier).start()
    
    # سناریو 2
    # همگام‌سازی با Lock
    # چند Process می‌خواهند همزمان به یک منبع مشترک دسترسی داشته باشند.
    # بدون Lock خروجی درهم می‌شود
    elif scenario == "2":

        senario_name = "همگام‌سازی Processها با Lock"

        html_file_name = "synchronizing_processes_1.html"

        second_senario()

    # سناریو 3
    # همگام‌سازی با Event
    # نشان دادن اینکه چند پردازه منتظر شروع یک عملیات می‌مانند.
    elif scenario == "3":

        senario_name = "همگام‌سازی Processها با Event"

        html_file_name = "synchronizing_processes_1.html"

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