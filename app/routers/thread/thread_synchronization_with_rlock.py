import threading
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


router = APIRouter(prefix="/thread/thread_synchronization_with_rlock", tags=["Thread synchronization with RLock"])

output_list = []


class Box:
    def __init__(self):
        
        # RLock
        self.lock = threading.RLock()

        self.total_items = 0
    
    def execute(self, value):
        # چک کردن Rlock
        with self.lock:
            self.total_items += value

    def add(self):
        # کار گرفتن و آزاد کردن Lock را انجام می دهد
        with self.lock:
            self.execute(1)
        # سپس قفل را آزاد کن

    def remove(self):
        # اگر قفل آزاد بود دستور بعدی رو اجرا کن
        # اگر قفل آزاد نبود منتظر بمون
        with self.lock:
            self.execute(-1)

def adder(box, items):

    #output_list.append (f'کارمند اول {format(items)} محصول اضافه کرد \n')

    log(f'کارمند اول {items} محصول اضافه کرد')

    while items:
        box.add()
        time.sleep(1)
        items -= 1
        #output_list.append (f' --> 1 محصول به انبار <b style="color:green">اضافه شد</b> \n')
        log(f' 1 محصول به انبار اضافه شد')

def remover(box, items):
    #output_list.append (f'کارمند دوم {format(items)} محصول حذف کرد \n')
    log(f'کارمند دوم {format(items)} محصول حذف کرد')

    while items:
        box.remove()
        time.sleep(1)
        items -= 1
        #output_list.append (f' 1 محصول از انبار کم شد')
        log(f' 1 محصول از انبار کم شد')


class AnbarArd:

    def __init__(self, initial_stock=500):
        self.mojodi_ard = initial_stock
        
        # Rlock
        self.lock = threading.RLock()

    def update_mojodi(self, amount):
        with self.lock:

            if self.mojodi_ard + amount < 0:
                #output_list.append ('<b style="color: red;">موجودی آرد کافی نیست</b>')
                log('موجودی آرد کافی نیست')
                return False

            mojodi_ghabli = self.mojodi_ard

            self.mojodi_ard += amount

            #output_list.append(f'<b style="color: blue;"> موجودی انبار:</b> {mojodi_ghabli} -> {self.mojodi_ard}')
            log(f' موجودی انبار: {mojodi_ghabli} -> {self.mojodi_ard}')
            return True

    def arze_ard(self, amount):
        # بررسی قفل
        with self.lock:
            #output_list.append(f'<b style="color: green;">کامیون: </b>ورود {amount} کیسه آرد به انبار')
            log(f'کامیون: ورود {amount} کیسه آرد به انبار')
            time.sleep(1)
            return self.update_mojodi(amount)

    def tozi_ard(self, amount, name_nanvaii):
        # بررسی قفل
        with self.lock:
            #output_list.append(f' <b style="color: red;">تحویل</b> {amount} کیسه آرد به نانوایی <b>{name_nanvaii}</b>')
            log(f' تحویل {amount} کیسه آرد به نانوایی {name_nanvaii}')
            time.sleep(1)
            return self.update_mojodi(-amount)

    def check_stock(self):
        with self.lock:
            #output_list.append(f' موجودی فعلی آرد:{self.mojodi_ard}')
            log(f' موجودی فعلی آرد:{self.mojodi_ard}')

def tamin_konande(anbar):
    for _ in range(3):
        anbar.arze_ard(random.randint(50,100))

def nanvaii(anbar, name):
    for _ in range(4):
        anbar.tozi_ard(random.randint(20,60), name)


class Wallet:
    def __init__(self, initial_balance=0):
        self.lock = threading.RLock()
        self.balance = initial_balance

    def change_balance(self, amount):
        with self.lock:
            if self.balance + amount < 0:
                #output_list.append(f'<b style="color: red;">موجودی کافی نیست</b>')
                log(f'موجودی کافی نیست')
                return False

            old_balance = self.balance
            time.sleep(0.5)  # شبیه‌سازی پردازش
            self.balance += amount
            #output_list.append(f'<b>تغییر موجودی</b> {old_balance} --> {self.balance}')
            log(f'تغییر موجودی {old_balance} --> {self.balance}')
            return True

    def variz(self, amount):
        with self.lock:
            #output_list.append(f'<b style="color: green;">واریز: </b> {amount}')
            log(f'واریز: {amount}')
            return self.change_balance(amount)

    def bardasht(self, amount):
        with self.lock:
            #output_list.append(f'<b style="color: red;">برداشت: </b>{amount}')
            log(f'برداشت: {amount}')
            return self.change_balance(-amount)

    def get_balance(self):
        with self.lock:
            return self.balance
        
def variz_konandeh(wallet, items):
    while items:
        wallet.variz(random.randint(10, 50))
        items -= 1
        time.sleep(1.5)

def bardasht_konandeh(wallet, items):
    while items:
        wallet.bardasht(random.randint(20, 60))
        items -= 1
        time.sleep(1)

@router.get("/{scenario}")
def run_threads( scenario: str ):

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()
    output_list.clear()
    
    # افزایش و کاهش موجودی انبار به صورت همزمان
    if scenario == '1':

        senario_name = "همگام‌سازی نخ‌ها با RLock به صورت همزمان"
        html_file_name = "thread_synchronization_with_rlock_1.html"

        box = Box()
        t1 = threading.Thread(target=adder, args=(box, random.randint(10,20)))
        t2 = threading.Thread(target=remover, args=(box, random.randint(1,10)))

        t1.start()
        t2.start()

        t1.join()
        t2.join()

    #سناریو: انبار مرکزی آرد
    if scenario == '2':

        senario_name = "مدیریت توزیع آرد"
        html_file_name = "thread_synchronization_with_rlock_2.html"

        anbar = AnbarArd(300)

        t1 = threading.Thread(target=tamin_konande, args=(anbar,))
        t2 = threading.Thread(target=nanvaii, args=(anbar,"احمدی"))
        t3 = threading.Thread(target=nanvaii, args=(anbar,"محمدی"))

        t1.start()
        t2.start()
        t3.start()

        t1.join()
        t2.join()
        t3.join()

        anbar.check_stock()

    # برداشت و واریز به یک کیف پول دیجیتال به صورت هزمان توسط دونفر
    if scenario == '3':

        senario_name = "همگام‌سازی نخ‌ها با RLock به صورت همزمان"
        html_file_name = "thread_synchronization_with_rlock_3.html"

        wallet = Wallet(100)

        t1 = threading.Thread(target=variz_konandeh, args=(wallet, random.randint(1,5)))
        t2 = threading.Thread(target=bardasht_konandeh, args=(wallet, random.randint(1,5)))

        t1.start()
        t2.start()

        t1.join()
        t2.join()

        output_list.append(f'موجودی نهایی: {wallet.get_balance()}')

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
