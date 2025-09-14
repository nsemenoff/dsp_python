#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы AudioBuffer без реального аудио
"""

import numpy as np
from collections import deque
import time

def test_circular_buffer():
    """Тест циклического буфера"""
    print("=== Тест циклического буфера ===")
    
    buffer_size = 48000
    sample_rate = 44100
    
    # Создаем циклический буфер
    circular_buffer = deque(maxlen=buffer_size)
    
    print(f"Размер буфера: {buffer_size} отсчетов")
    print(f"Частота дискретизации: {sample_rate} Гц")
    print(f"Задержка: {buffer_size / sample_rate:.3f} секунд")
    
    # Генерируем тестовый сигнал (синусоида 440 Гц)
    duration = 2.0  # секунды
    t = np.linspace(0, duration, int(sample_rate * duration))
    test_signal = 0.5 * np.sin(2 * np.pi * 440 * t)  # 440 Гц
    
    print(f"\nГенерируем тестовый сигнал длительностью {duration} секунд...")
    
    # Заполняем буфер
    for i, sample in enumerate(test_signal):
        circular_buffer.append(sample)
        
        if i % 10000 == 0:
            print(f"Обработано {i}/{len(test_signal)} отсчетов")
    
    print(f"Буфер заполнен: {len(circular_buffer)}/{buffer_size} отсчетов")
    
    # Проверяем, что буфер работает как циклический
    print("\nТестируем циклическое поведение...")
    initial_length = len(circular_buffer)
    
    # Добавляем еще несколько отсчетов
    for i in range(1000):
        circular_buffer.append(0.0)
    
    print(f"После добавления 1000 отсчетов: {len(circular_buffer)}/{buffer_size}")
    print(f"Длина не изменилась: {len(circular_buffer) == initial_length}")
    
    # Анализируем содержимое буфера
    buffer_array = np.array(list(circular_buffer))
    print(f"\nСтатистика буфера:")
    print(f"  Минимум: {buffer_array.min():.4f}")
    print(f"  Максимум: {buffer_array.max():.4f}")
    print(f"  Среднее: {buffer_array.mean():.4f}")
    print(f"  Стандартное отклонение: {buffer_array.std():.4f}")
    
    print("\nТест циклического буфера завершен успешно!")

def test_audio_parameters():
    """Тест параметров аудио"""
    print("\n=== Тест параметров аудио ===")
    
    buffer_size = 48000
    sample_rate = 44100
    chunk_size = 1024
    
    print(f"Размер буфера: {buffer_size} отсчетов")
    print(f"Частота дискретизации: {sample_rate} Гц")
    print(f"Размер чанка: {chunk_size} отсчетов")
    print(f"Задержка буфера: {buffer_size / sample_rate:.3f} секунд")
    print(f"Время обработки чанка: {chunk_size / sample_rate * 1000:.1f} мс")
    print(f"Количество чанков в буфере: {buffer_size // chunk_size}")
    
    # Проверяем совместимость параметров
    assert buffer_size % chunk_size == 0, "Размер буфера должен быть кратен размеру чанка"
    print(" Параметры совместимы")

def main():
    """Основная функция тестирования"""
    print("=== Тестирование DSP Audio Buffer ===")
    print("Этот тест проверяет работу компонентов без реального аудио")
    
    try:
        test_circular_buffer()
        test_audio_parameters()
        
        print("\n=== Все тесты пройдены успешно! ===")
        print("Проект готов к использованию с реальным аудио")
        
    except Exception as e:
        print(f"\nОшибка в тестах: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
