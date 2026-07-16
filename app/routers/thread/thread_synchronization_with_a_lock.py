import threading
import time
import os
from threading import Thread
from random import randint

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

router = APIRouter(prefix="/thread/thread_synchronization_with_a_lock", tags=["Thread synchronization with a lock"])

output_list = []

# Lock Definition
threadLock = threading.Lock()

class MyThreadClass (Thread):

    def __init__(self, name, duration, kind):
        Thread.__init__(self)
        self.name = name
        self.duration = duration
        self.kind = kind

    def run(self):

        #Acquire the Lock
        threadLock.acquire()

        if self.kind == 'nanvaii':
            #output_list.append (f'---> <b style="color: red;"> {self.name} </b> درحال گرفتن {self.duration} عدد نان \n')
            log(f' {self.name} درحال گرفتن {self.duration} عدد نان')
            time.sleep(self.duration)
            #output_list.append ( f'---> <b style="color: green;">{self.name} {self.duration} عدد </b> نان گرفت\n' )
            log( f' {self.name} {self.duration} عدد نان گرفت' )
            
            #Release the Lock
            threadLock.release()

        elif self.kind == 'nanvaii_parallel':

            #output_list.append (f'---> <b style="color: red;"> {self.name} </b> درحال گرفتن {self.duration} عدد نان \n')
            log(f' {self.name} درحال گرفتن {self.duration} عدد نان ')

            #Release the Lock
            # important قبل از زمان خواب
            threadLock.release()

            time.sleep(self.duration)
            #output_list.append ( f'---> <b style="color: green;">{self.name} {self.duration} عدد </b> نان گرفت\n' )
            log( f'{self.name} {self.duration} عدد نان گرفت' )

        elif self.kind == 'pezeshk':
            #output_list.append ( f'---> <b style="color: red;">{self.name} </b> منتظر ویزیت است\n' )
            log( f' {self.name} منتظر ویزیت است' )
            
            #Release the Lock
            time.sleep(self.duration)

            #output_list.append ( f'---> <b style="color: green;">{self.name} {self.duration} دقیقه </b> ویزیت شد\n' )
            log( f' {self.name} {self.duration} دقیقه ویزیت شد' )
            
            #Release the Lock
            threadLock.release()


@router.get("/{scenario}")

def run_threads( scenario: str ):

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()

    output_list.clear()

    #صف نانوایی متوالی با Rlock
    if scenario == '1':

        # Thread Creation
        thread1 = MyThreadClass("ایوب ", randint(1,3), 'nanvaii')
        thread2 = MyThreadClass("محمد ", randint(1,3), 'nanvaii')
        thread3 = MyThreadClass("سعید ", randint(1,3), 'nanvaii')
        thread4 = MyThreadClass("امین ", randint(1,3), 'nanvaii')
        thread5 = MyThreadClass("امیر ", randint(1,3), 'nanvaii')
        thread6 = MyThreadClass("محسن ", randint(1,3), 'nanvaii')
        thread7 = MyThreadClass("رضا ", randint(1,3), 'nanvaii')
        thread8 = MyThreadClass("میثم ", randint(1,3), 'nanvaii')
        thread9 = MyThreadClass("نیما ", randint(1,3), 'nanvaii')

        senario_name = "پیاده سازی صف متوالی نانوایی با Rlock"
        html_file_name = "thread_synchronization_with_a_lock_1.html"

        # Thread Running
        thread1.start()
        thread2.start()
        thread3.start()
        thread4.start()
        thread5.start()
        thread6.start()
        thread7.start()
        thread8.start()
        thread9.start()

        # Thread joining
        thread1.join()
        thread2.join()
        thread3.join()
        thread4.join()
        thread5.join()
        thread6.join()
        thread7.join()
        thread8.join()
        thread9.join()

    # صف نانوایی موازی
    if scenario == '2':

        # Thread Creation
        thread1 = MyThreadClass("ایوب ", randint(1,3), 'nanvaii_parallel')
        thread2 = MyThreadClass("محمد ", randint(1,3), 'nanvaii_parallel')
        thread3 = MyThreadClass("سعید ", randint(1,3), 'nanvaii_parallel')
        thread4 = MyThreadClass("امین ", randint(1,3), 'nanvaii_parallel')
        thread5 = MyThreadClass("امیر ", randint(1,3), 'nanvaii_parallel')
        thread6 = MyThreadClass("محسن ", randint(1,3), 'nanvaii_parallel')
        thread7 = MyThreadClass("رضا ", randint(1,3), 'nanvaii_parallel')
        thread8 = MyThreadClass("میثم ", randint(1,3), 'nanvaii_parallel')
        thread9 = MyThreadClass("نیما ", randint(1,3), 'nanvaii_parallel')

        senario_name = "پیاده سازی صف متوالی نانوایی با Rlock"
        html_file_name = "thread_synchronization_with_a_lock_2.html"

        # Thread Running
        thread1.start()
        thread2.start()
        thread3.start()
        thread4.start()
        thread5.start()
        thread6.start()
        thread7.start()
        thread8.start()
        thread9.start()

        # Thread joining
        thread1.join()
        thread2.join()
        thread3.join()
        thread4.join()
        thread5.join()
        thread6.join()
        thread7.join()
        thread8.join()
        thread9.join()

    # پیاده سازی ویزیت دکتر با Lock
    if scenario == '3':

        senario_name = "پیاده سازی ویزیت پزشک با Lock"
        html_file_name = "thread_synchronization_with_a_lock_3.html"

        thread1 = MyThreadClass("احمد", randint(1,3), 'pezeshk')
        thread2 = MyThreadClass("محمد ", randint(1,3), 'pezeshk')
        thread3 = MyThreadClass("سعید ", randint(1,3), 'pezeshk')
        thread4 = MyThreadClass("امین ", randint(1,3), 'pezeshk')
        thread5 = MyThreadClass("امیر ", randint(1,3), 'pezeshk')
        thread6 = MyThreadClass("محسن ", randint(1,3), 'pezeshk')
        thread7 = MyThreadClass("رضا ", randint(1,3), 'pezeshk')
        thread8 = MyThreadClass("میثم ", randint(1,3), 'pezeshk')
        thread9 = MyThreadClass("نیما ", randint(1,3), 'pezeshk')

        # Thread Running
        thread1.start()
        thread2.start()
        thread3.start()
        thread4.start()
        thread5.start()
        thread6.start()
        thread7.start()
        thread8.start()
        thread9.start()

        # Thread joining
        thread1.join()
        thread2.join()
        thread3.join()
        thread4.join()
        thread5.join()
        thread6.join()
        thread7.join()
        thread8.join()
        thread9.join()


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