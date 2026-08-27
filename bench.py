import time         #импорты
import tracemalloc  #для замера памяти
import random
import os
import platform     #для определния платформы
import sys      #для работы с интерпритатором
import matplotlib.pyplot as plt

try:                    #проверка на наличие файла
    import file_sorti
except ImportError:
    print("[Ошибка] Не удалось найти file_sorti.py!")
    sys.exit(1)

SIZES = [10, 500, 1000, 50000, 1000000]     #задаем данные
dtypes = ['Random', 'Sorted', 'Reversed', 'Almost Sorted']
ALGORITHMS = {
    'Bubble': file_sorti.bubble_sort, 'Selection': file_sorti.selection_sort, 'Insertion': file_sorti.insertion_sort,
    'Quick': file_sorti.quick_sort, 'Merge': file_sorti.merge_sort, 'Heap': file_sorti.heap_sort,
    'Counting': file_sorti.counting_sort, 'Radix': file_sorti.radix_sort, 'Bucket': file_sorti.bucket_sort
}

def generate_data(size, dtype):     #генерация наборов чисел
    if dtype == 'Random': 
        return [random.randint(-10000, 10000) for _ in range(size)]
    elif dtype == 'Sorted': 
        return list(range(size))
    elif dtype == 'Reversed': 
        return list(range(size, 0, -1))
    elif dtype == 'Almost Sorted':
        arr = list(range(size))
        swap_count = max(1, int(size * 0.05) // 2)      #число пар , которые надо поменять(чтобы бы было поломано ровно 5%)
        for _ in range(swap_count):
            x1 = random.randint(0, size - 1)
            x2 = random.randint(0, size - 1)
            while x2 == x1:     # ловля не точности (чтобы было строго 5 процентов(без малейшего шанса на повторение))
                x2 = random.randint(0, size - 1)
            arr[x1], arr[x2] = arr[x2], arr[x1]
        return arr

def main():
    os_name = "Win" if "windows" in platform.system().lower() else "Linux"
    interpreter = "PyPy" if "pypy" in sys.version.lower() else "CPython"
    project_root = os.getcwd()  # Get Current Working Directory
    img_dir = os.path.join(project_root, 'img') #склеивает пути
    readme_path = os.path.join(project_root, 'README.md')
    os.makedirs(img_dir, exist_ok=True) #команда создает папку IMG , exist для того чтобы при наличии папки не выдало ошибку
    plot_data = {dt: {alg: {'sizes': [], 'times': [], 'memory': []} for alg in ALGORITHMS} for dt in dtypes} #большой словарь для методов списка , со списками внутри из алгоритмов(внутри каждого списка алгоритма есть данные о памяти и т.д.)
    table_rows_list = [] #список для текстовых результатов
    print(f" ОС: {os_name} | Интерпретатор: {interpreter}")
    print(f" ФАЙЛЫ СОХРАНЯЮТСЯ СЮДА: {project_root}")
    
    total_tests = len(ALGORITHMS) * len(dtypes) #общее количество тестов
    current_test_idx = 0        #счетчик
    
    for alg_name, sort_func in ALGORITHMS.items():
        print(f"\n Тестируем алгоритм: {alg_name}")
        for dtype in dtypes:
            current_test_idx += 1
            print(f"  [{current_test_idx}/{total_tests}] Метод: {dtype} --- ", end="", flush=True) #end запрещает Питону делать автоматический перенос строки после вывода текста.
            #Команда flush=True силой заставляет консоль отобразить этот текст мгновенно, не дожидаясь окончания внутренних вычислений.
            metrics_per_size = {} #Для временных результатов времени и памяти
            
            for size in SIZES:      #перебор всех размеров
                if alg_name in ['Bubble', 'Selection', 'Insertion'] and size >= 50000:
                    metrics_per_size[size] = "*Скип*"
                    continue    #чтобы программа не зависала
                if alg_name in ['Bubble', 'Selection', 'Insertion', 'Bucket'] and size >= 1000000:
                    metrics_per_size[size] = "*Скип*"
                    continue
                if alg_name == 'Quick' and dtype in ['Sorted', 'Reversed'] and size >= 50000:
                    metrics_per_size[size] = "*Скип (Рекурсия)*"
                    continue

                try:
                    data = generate_data(size, dtype)         
                    tracemalloc.start() #Команда start() запускает системное слежение за оперативной памятью
                    tracemalloc.reset_peak() #reset_peak() сбрасывает внутренний счётчик «пика» на ноль, чтобы прошлые тесты не влияли на текущие цифры.        
                    start_time = time.perf_counter() #таймер
                    sort_func(data.copy())
                    end_time = time.perf_counter()
                    
                    _, peak_memory = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    #(не смог разобраться) Функция get_traced_memory() возвращает два числа: память прямо сейчас и максимальную (пиковую) память за всё время теста.
                    # Текущая память нам не нужна, поэтому мы отбрасываем её в пустую переменную-заглушку _, а пиковое значение сохраняем в peak_memory. 
                    # Команда stop() полностью отключает слежку, чтобы не тратить ресурсы ПК.
                    ms = (end_time - start_time) * 1000
                    kb = peak_memory / 1024
                    
                    metrics_per_size[size] = f"{ms:.2f} мс  ;  {kb:.1f} КБ"
                    
                    plot_data[dtype][alg_name]['sizes'].append(size)
                    plot_data[dtype][alg_name]['times'].append(ms)
                    plot_data[dtype][alg_name]['memory'].append(kb)
                    
                except Exception as e:
                    tracemalloc.stop()
                    metrics_per_size[size] = "*Ошибка*"
            print("ОК")
            m10 = metrics_per_size.get(10, "-")     #Если этот размер успешно посчитался, мы получим строчку с миллисекундами. А если этот размер попал под защитный щит и был пропущен («Скип»), то вместо ошибки программа аккуратно подставит обычный прочерк 
            m500 = metrics_per_size.get(500, "-")
            m1k = metrics_per_size.get(1000, "-")
            m50k = metrics_per_size.get(50000, "-")
            m1m = metrics_per_size.get(1000000, "-")
            
            row_md = f"| {os_name} | {interpreter} | **{alg_name}** ({dtype}) | {m10} | {m500} | {m1k} | {m50k} | {m1m} |"
            table_rows_list.append(row_md) #собираем инфу в целое
            
    #Graphics------------------------------------------------------------
    print("\n Рисуем и сохраняем 8 графиков")
    file_names = {'Random': 'random', 'Sorted': 'sorted', 'Reversed': 'reversed', 'Almost Sorted': 'almost_sorted'}
    
    for dt in dtypes:
        suffix = file_names[dt]
        plt.figure(figsize=(10, 5)) #создает пространство для времени 10 дюймов на 5 дюймов
        for alg in ALGORITHMS:
            if plot_data[dt][alg]['sizes']: #проверка на наличие размера
                plt.plot(plot_data[dt][alg]['sizes'], plot_data[dt][alg]['times'], marker='o', label=alg) #Параметр marker='o' приказывает ставить жирные круглые точки на узлах графика, а label=alg — запоминает имя алгоритма для будущей подсказки.
        plt.xscale('log'); plt.yscale('log'); #логарифмическая шкала
        plt.grid(True) #Команда plt.grid(True) рисует на заднем фоне удобную клетчатую сетку.
        plt.xlabel('N'); plt.ylabel('Время, мс'); 
        plt.title(f'Время ({dt})'); 
        plt.legend() #легенда для графиков
        plt.savefig(os.path.join(img_dir, f'time_{suffix}.png'));  #. Функция plt.savefig склеивает путь к папке img с именем файла и сохраняет картинку
        plt.close()

        #тоже самое только для памяти
        plt.figure(figsize=(10, 5))
        for alg in ALGORITHMS:
            if plot_data[dt][alg]['sizes']:
                plt.plot(plot_data[dt][alg]['sizes'], plot_data[dt][alg]['memory'], marker='s', label=alg)
        plt.xscale('log'); plt.yscale('log'); 
        plt.grid(True)
        plt.xlabel('N'); plt.ylabel('Память, КБ'); 
        plt.title(f'Память ({dt})'); 
        plt.legend()
        plt.savefig(os.path.join(img_dir, f'memory_{suffix}.png')); 
        plt.close()

    #Запись отчета
    print("\n Записываем отчёт README.md")
    table_content_md = "\n".join(table_rows_list) #обьединяем все результаты и разделяем их (\n)

    readme_template = """# Экспериментальный анализ алгоритмов сортировки (Python)

1. Характеристики тестовой машины

| Компонент | Значение |
| :--- | :--- |
| **Модель ПК** | ASUS Vivibook S14/S16 |
| **Процессор** | Intel Core i7-13620H (2.40 GHz) |
| **Ядра/потоки** | 10 ядер / 16 потоков |
| **Оперативная память** | 16 Гб DDR5 5200(Мт/с) |
| **Накопитель** | NVMe SSD 512 Гб |
| **Версии компиляторов** | GCC 13.2, Clang 17.0, MSVC 19.38 |

2. Результаты бенчмарка

| ОС | Интерпретатор | Алгоритм (Сценарий) | N=10 | N=500 | N=1000 | N=50000 | N=1000000 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
__TABLE_DATA__

## 3. Анализ:
    Особенности: Исключение библиотечных зависимостей, Увеличен предел, Безопасный пропуск(без долгих ожиданий)
    Основные различия и закономерности:  A) Квадратичная группа : Bubble Sort, Selection Sort и Insertion Sort показывают приемлемые результаты только на малых масштабах N=10 и N=500.
                                         При этом Insertion Sort (вставками) — абсолютный лидер в своей группе, так как совершает меньше всего лишних проходов на почти отсортированных данных.
                                         Б) Быстрая группа (O(N log N): Quick Sort, Merge Sort и Heap Sort демонстрируют стабильную скорость на больших масштабах.
                                           Однако на изначально упорядоченных массивах (Sorted и Reversed) базовая Quick Sort резко деградирует до O(N^2) и потребляет колоссальное количество шагов рекурсии из-за неудачного выбора опорного элемента (середина).
                                         В) Линейная группа (O(N)): Сортировка подсчетом (Counting Sort) — абсолютный лидер по чистой скорости на объемах в 1 000 000 элементов.
                                           На малых масштабах (N=10) она, напротив, проигрывает из-за фиксированных затрат времени на создание и обнуление частотного массива под диапазон чисел.
    Предполагаемые причины различий : На сверхбольших объемах (N=1_000_000) ручной Bucket Sort сильно замедляется.
"""

    final_text = readme_template.replace("__TABLE_DATA__", table_content_md)
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(final_text.strip())
    print(f"\n ВСЁ ГОТОВО! Проверьте папку {project_root} — там теперь лежат README.md и папка img с графиками.")

if __name__ == '__main__':
    main()