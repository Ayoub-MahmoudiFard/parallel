import time
import threading

from fastapi import APIRouter
from pathlib import Path
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/thread/determining_the_current_thread", tags=["Determining the current thread"])
output_list = []

def function_A():
    output_list.append( f'<b style="color: red;"> {threading.currentThread().getName()} </b> --> در حال نوشتن گزارش \n')
    time.sleep(2)
    output_list.append(f'<b style="color: green;"> {threading.currentThread().getName()} </b> --> تحویل گزارش \n')

def function_B():
    output_list.append(f'<b style="color: red;"> {threading.currentThread().getName()} </b> --> در حال نوشتن گزارش \n')
    time.sleep(2)
    output_list.append(f'<b style="color: green;"> {threading.currentThread().getName()} </b> --> تحویل گزارش \n')

def function_C():
    output_list.append(f'<b style="color: red;"> {threading.currentThread().getName()} </b> --> در حال نوشتن گزارش \n')
    time.sleep(2)
    output_list.append(f'<b style="color: green;"> {threading.currentThread().getName()} </b> --> تحویل گزارش \n')

@router.get("/{scenario}")
def run_threads( scenario: str ):

    output_list.clear()

    senario_name = ''
    html_file_name = ''

    start = time.perf_counter()

    start = time.perf_counter()
    t1 = threading.Thread(name='کارمد 1', target=function_A)
    t2 = threading.Thread(name='کارمند 2', target=function_B)
    t3 = threading.Thread(name='کارمند 3',target=function_C)

    if scenario == '1':

        senario_name = "ارائه گزارش کار همزمان"
        html_file_name = "determining_the_current_thread_1.html"

        t1.start()
        t2.start()
        t3.start()
        t1.join()
        t2.join()
        t3.join()
    
    if scenario == '2':

        senario_name = "ارائه گزارش کار نوبتی"
        html_file_name = "determining_the_current_thread_2.html"
        
        t1.start()
        t1.join()

        t2.start()
        t2.join()

        t3.start()
        t3.join()
    
    if scenario == '3':

        senario_name = "ارائه گزارش کار با وفقه"
        html_file_name = "determining_the_current_thread_3.html"

        t1.start()
        t1.join()

        time.sleep(1)

        t2.start()
        t3.start()

        time.sleep(1)
        
        t2.join()
        t3.join()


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