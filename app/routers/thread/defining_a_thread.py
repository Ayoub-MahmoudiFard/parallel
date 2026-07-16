import time

import threading
from fastapi import APIRouter

#
from pathlib import Path
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/thread/defining_a_thread", tags=["Defining a thread"])

def my_func(thread_number, output_list):
    time.sleep(1)

    msg = f"my_func called by thread N°{thread_number}"
    output_list.append(msg) # برای بازگشت به کاربر

def senario_sequential():
    threads = []
    output_list = []

    start = time.perf_counter()

    for i in range(10):
        t = threading.Thread(target=my_func, args=(i, output_list))
        threads.append(t)
        t.start()
        t.join()

    end = time.perf_counter()

    #
    current_file_path = Path(__file__).resolve()
    with open(
        current_file_path.parent.parent.parent /"templates"/"reports_thread"/"defining_a_thread_1.html"
        , "r"
        , encoding="utf-8"
        ) as f: html_content = f.read()

    return {
        "senario_name": "پردازش متوالی",
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }

def senario_parallel():
    threads = []
    output_list = []

    start = time.perf_counter()

    for i in range(10):
        t = threading.Thread(target=my_func, args=(i, output_list))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    end = time.perf_counter()

    #
    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_thread"/"defining_a_thread_2.html", "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": "پردازش موازی",
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }

def senario_box():
    threads = []
    output_list = []

    start = time.perf_counter()

    for i in range(10):
        t = threading.Thread(target=my_func, args=(i, output_list))
        threads.append(t)
        t.start()

        if i % 3 == 0:
            t.join()

    for t in threads:
        if i % 3 != 0:
            t.join()

    end = time.perf_counter()

    #
    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_thread"/"defining_a_thread_3.html", "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": "پردازش موازی محدود",
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }

@router.get("/{scenario}")
def run_threads( scenario: str ):
    if scenario == '1':
        return senario_sequential()

    elif scenario == "2":
        return senario_parallel()

    elif scenario == "3":
        return senario_box()
