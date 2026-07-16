from random import randrange
from threading import Barrier, Thread
from time import ctime, sleep

import time
import random

from datetime import datetime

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

router = APIRouter(prefix="/thread/thread_synchronization_with_a_barrier", tags=["Thread synchronization with a barrier"])

output_list = []

num_runners = 4
finish_line = Barrier(num_runners)
runners = ['Huey', 'Dewey', 'Louie', 'test']

# سناریو اول
def runner():

    #هیچ‌کس نمی‌تواند از خط پایان عبور کند تا زمانی که همه به آن برسند.
    name = runners.pop()
    sleep(randrange(2, 5))
    log (f'%s reached the barrier at: %s ' % (name, ctime()))
    finish_line.wait()


### تابع سناریو دوم
num_workers = 4
phase_barrier = Barrier(num_workers)

def worker(name):

    # مرحله اول
    sleep(random.randint(1,3))
    log(f"{name} مرحله آماده‌سازی را تمام کرد.")
    phase_barrier.wait()

    # مرحله دوم
    sleep(random.randint(1,3))
    log(f"{name} مرحله مونتاژ را تمام کرد.")
    phase_barrier.wait()

    # مرحله سوم
    sleep(random.randint(1,3))
    log(f"{name} مرحله کنترل کیفیت را تمام کرد.")
    phase_barrier.wait()

    log(f"{name} پروژه را تکمیل کرد.")


### سناریو سوم
barrier = Barrier(4)

def runner_new(name):

    log(f"{name} در حال گرم کردن است.")

    time.sleep(random.randint(1,4))

    log(f"{name} آماده مسابقه شد.")

    #
    barrier.wait()

    log(f"{name} شروع به دویدن کرد.")

    time.sleep(random.randint(1,3))

    log(f"{name} به خط پایان رسید.")


@router.get("/{scenario}")
def run_threads( scenario: str ):

    global acquire_counter

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()
    output_list.clear()

    # سناریو اول
    # انتظار همه Threadها در یک نقطه و ادامه همزمان
    if scenario == '1':

        senario_name = "همگام‌سازی رشته‌ها با استفاده از مانع (Barrier)"
        html_file_name = "thread_synchronization_with_a_barrier_1.html"

        threads = []
        log (f'START RACE!!!!')

        for i in range(num_runners):
            threads.append(Thread(target=runner))
            threads[-1].start()

        for thread in threads:
            thread.join()
        
        log (f'Race over!')

    # سناریو دوم
    # استفاده مجدد از Barrier در چند مرحله (Reusable Barrier)
    # هیچ رباتی اجازه ورود به
    # مرحله بعد را ندارد تا همه مرحله فعلی را تمام کنند.
    elif scenario == "2":

        senario_name = "Barrier در چند مرحله"

        html_file_name = "thread_synchronization_with_a_barrier_1.html"

        barrier = Barrier(4)

        threads = []

        for i in range(4):

            t = Thread(target=worker,args=(f"Robot-{i+1}",))

            threads.append(t)

            t.start()

        for t in threads:

            t.join()

    # سناریو سوم
    # شروع همزمان مسابقه
    # چند دونده ابتدا گرم می‌کنند و آماده می‌شوند.
    # وقتی همه آماده شدند، مسابقه به طور همزمان شروع می‌شود.
    elif scenario == "3":

        senario_name = "شروع همزمان مسابقه با Barrier"

        html_file_name = "thread_synchronization_with_a_barrier_1.html"

        barrier = Barrier(4)
        threads = []
        for i in range(4):

            t = Thread(
                target=runner_new,
                args=(f"Runner-{i+1}",)
            )

            threads.append(t)

            t.start()

        for t in threads:

            t.join()


    end = time.perf_counter()

    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_thread"/ html_file_name, "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": senario_name,
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }