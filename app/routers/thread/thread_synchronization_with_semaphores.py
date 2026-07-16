import logging
import threading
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

router = APIRouter(prefix="/thread/thread_synchronization_with_semaphores", tags=["Thread synchronization with semaphores"])

output_list = []


def now_time():
    return datetime.now().strftime("%H:%M:%S")

def producer(product_id, semaphore):
    #global item
    time.sleep(2)
    #output_list.append(f'[{now_time()}]: <b style="color: green">{threading.currentThread().getName()}</b> کارش را روی محصول {product_id} انجام داد')
    log(f'[{now_time()}]: {threading.currentThread().getName()} کارش را روی محصول {product_id} انجام داد')
    
    # semaphore++
    semaphore.release()

def consumer(product_id, semaphore):
    #output_list.append(f'[{now_time()}]: <b style="color: red">{threading.currentThread().getName()}</b> منتظر است ... ')
    log(f'[{now_time()}]: {threading.currentThread().getName()} منتظر است ... ')

    # semaphore--
    semaphore.acquire()

    time.sleep(1)

    #output_list.append(f'[{now_time()}]: <b style="color: red">{threading.currentThread().getName()}</b> کارش را روی محصول {product_id} انجام داد')
    log(f'[{now_time()}]: {threading.currentThread().getName()} کارش را روی محصول {product_id} انجام داد')


def pomp_benzin(name, semaphore):
    log(f"{name} وارد جایگاه شد")

    with semaphore:
        log(f"{name} درحال بنزین زدن است")
        time.sleep(random.randint(2,4))
        log(f"{name} بنزین زد")

def rang_amizi(name, semaphore):

    with semaphore:
        log(f"{name} درحال رنگ آمیزی است")
        time.sleep(random.randint(2,4))
        log(f"{name} رنگ شد")


@router.get("/{scenario}")
def run_threads( scenario: str ):

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()
    output_list.clear()

    # خط تولید محصول با دو بازوی رباتیک و شروع ربات دوم قبل از داشتم محصول
    if scenario == '1':

        semaphore = threading.Semaphore(0)

        senario_name = "همگام‌سازی نخ‌ها با سمافورها"
        html_file_name = "thread_synchronization_with_semaphores_1.html"

        for i in range(10):

            item = random.randint(0, 1000)

            t1 = threading.Thread(name='ربات بسته بندی', target=consumer, args=(item,semaphore,))
            t2 = threading.Thread(name='ربات درپوش بند', target=producer, args=(item,semaphore,))
            t1.start()
            t2.start()
            t1.join()
            t2.join()
        
    # پیاده سازی پمپ بنزین با سمافور
    if scenario == '2':

        # ظرفیت پمپ بنزین 3 ماشین همزمان
        semaphore = threading.Semaphore(3)

        senario_name = "شبیه سازی پمپ بنزین با سمافور"
        html_file_name = "thread_synchronization_with_semaphores_2.html"

        threads = []
        for i in range(10):
        
            t = threading.Thread(target=pomp_benzin, args=(f"ماشین {i+1}",semaphore,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

    if scenario == '3':

        # ظرفیت خط تولید 5 ماشین همزمان
        semaphore = threading.Semaphore(5)

        senario_name = "شبیه سازی استخر رنگ آمیزی خودرو"
        html_file_name = "thread_synchronization_with_semaphores_3.html"

        threads = []
        for i in range(10):
        
            t = threading.Thread(target=rang_amizi, args=(f"ماشین {i+1}",semaphore,))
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