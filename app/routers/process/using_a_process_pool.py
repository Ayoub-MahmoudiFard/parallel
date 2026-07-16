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

router = APIRouter(prefix="/process/using_a_process_pool", tags=["Using a process pool"])

output_list = []

### توابع سناریو 1
def function_square(data):
    result = data*2
    return result

### توابع سناریو 2
def calculate_square(number):

    time.sleep(random.randint(1,3))

    result = number ** 2

    log(f"{number}² = {result}")

    return result

def second_senario():

    pool = multiprocessing.Pool(processes=4)

    results = []

    for i in range(1,11):

        result = pool.apply_async(
            calculate_square,
            args=(i,)
        )

        results.append(result)

    log("تمام Taskها به Pool ارسال شدند.")

    values = []

    for result in results:

        values.append(result.get())

    log(f"نتایج : {values}")

    pool.close()

    pool.join()

### توابع سناریو 3
def multiply(a,b):

    result = a*b

    log(f"{a} × {b} = {result}")

    return result

def third_senario():

    numbers = [
        (2,3),
        (5,6),
        (7,8),
        (4,9),
        (10,11)
    ]

    pool = multiprocessing.Pool(processes=3)

    results = pool.starmap(
        multiply,
        numbers
    )

    pool.close()
    pool.join()

    log(f"Results : {results}")

@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    if scenario == '1':
        senario_name = "استفاده از استخر پردازش‌ها"
        html_file_name = "using_a_process_pool_1.html"

        inputs = list(range(0,100))
        pool = multiprocessing.Pool(processes=4)
        pool_outputs = pool.map(function_square, inputs)
        pool.close()
        pool.join()

        print ('Pool :', pool_outputs)

    # سناریو 2
    # ستفاده از apply_async()
    # نشان دادن اینکه می‌توان یک کار را به Pool سپرد
    # بدون منتظر ماندن، برنامه اصلی به اجرای خود ادامه دهد.
    # apply() و apply_async()
    elif scenario == "2":

        senario_name = "اجرای غیرهمزمان با Process Pool"

        html_file_name = "using_a_process_pool_1.html"

        second_senario()
        
    # سناریو 3
    # استفاده از starmap()
    # استفاده از چند پارامتر
    elif scenario == "3":

        senario_name = "ارسال چند پارامتر با starmap"

        html_file_name = "using_a_process_pool_1.html"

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