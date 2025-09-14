import pyaudio
import numpy as np
import threading
import time
from collections import deque
import queue

class AudioBuffer:
    def __init__(self, buffer_size=48000, sample_rate=44100, chunk_size=1024):
        """
        Инициализация аудио буфера
        
        Args:
            buffer_size: Размер циклического буфера в отсчетах (48000)
            sample_rate: Частота дискретизации (44100 Гц)
            chunk_size: Размер чанка для чтения/записи
        """
        self.buffer_size = buffer_size
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        
        # Циклический буфер для хранения аудио данных
        self.circular_buffer = deque(maxlen=buffer_size)
        
        # Инициализация PyAudio
        self.audio = pyaudio.PyAudio()
        
        # Потоки для записи и воспроизведения
        self.input_stream = None
        self.output_stream = None
        
        # Флаги управления
        self.is_running = False
        self.is_recording = False
        self.is_playing = False
        
        # Очереди для передачи данных между потоками
        self.input_queue = queue.Queue()
        self.output_queue = queue.Queue()
        
        print(f"Аудио буфер инициализирован:")
        print(f"  Размер буфера: {buffer_size} отсчетов")
        print(f"  Частота дискретизации: {sample_rate} Гц")
        print(f"  Размер чанка: {chunk_size} отсчетов")
        print(f"  Задержка буфера: {buffer_size / sample_rate:.3f} секунд")

    def setup_audio_streams(self):
        """Настройка аудио потоков"""
        try:
            # Поток для записи с микрофона
            self.input_stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self.input_callback
            )
            
            # Поток для воспроизведения на динамик
            self.output_stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.sample_rate,
                output=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self.output_callback
            )
            
            print("Аудио потоки успешно настроены")
            return True
            
        except Exception as e:
            print(f"Ошибка настройки аудио потоков: {e}")
            return False

    def input_callback(self, in_data, frame_count, time_info, status):
        """Callback функция для записи аудио"""
        if self.is_recording:
            # Конвертируем байты в numpy массив
            audio_data = np.frombuffer(in_data, dtype=np.float32)
            
            # Добавляем данные в очередь
            self.input_queue.put(audio_data.copy())
        
        return (None, pyaudio.paContinue)

    def output_callback(self, in_data, frame_count, time_info, status):
        """Callback функция для воспроизведения аудио"""
        if self.is_playing:
            try:
                # Получаем данные из очереди
                audio_data = self.output_queue.get_nowait()
                return (audio_data.tobytes(), pyaudio.paContinue)
            except queue.Empty:
                # Если нет данных, возвращаем тишину
                silence = np.zeros(frame_count, dtype=np.float32)
                return (silence.tobytes(), pyaudio.paContinue)
        
        return (None, pyaudio.paContinue)

    def process_audio_data(self):
        """Основной цикл обработки аудио данных"""
        print("Запуск обработки аудио данных...")
        
        while self.is_running:
            try:
                # Получаем данные с микрофона
                if not self.input_queue.empty():
                    audio_chunk = self.input_queue.get_nowait()
                    
                    # Добавляем данные в циклический буфер
                    for sample in audio_chunk:
                        self.circular_buffer.append(sample)
                    
                    # Если буфер заполнен, отправляем данные на динамик
                    if len(self.circular_buffer) == self.buffer_size:
                        # Конвертируем буфер в numpy массив
                        buffer_data = np.array(list(self.circular_buffer))
                        
                        # Отправляем данные в очередь воспроизведения
                        self.output_queue.put(buffer_data)
                        
#                        print(f"Данные отправлены на динамик. Размер буфера: {len(buffer_data)}")
                
                # Небольшая задержка для предотвращения перегрузки CPU
                time.sleep(0.001)
                
            except Exception as e:
                print(f"Ошибка в обработке аудио: {e}")
                break

    def start(self):
        """Запуск обработки аудио"""
        if not self.setup_audio_streams():
            return False
        
        self.is_running = True
        self.is_recording = True
        self.is_playing = True
        
        # Запускаем потоки
        self.input_stream.start_stream()
        self.output_stream.start_stream()
        
        # Запускаем обработку данных в отдельном потоке
        self.processing_thread = threading.Thread(target=self.process_audio_data)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
        print("Обработка аудио запущена")
        return True

    def stop(self):
        """Остановка обработки аудио"""
        print("Остановка обработки аудио...")
        
        self.is_running = False
        self.is_recording = False
        self.is_playing = False
        
        # Останавливаем потоки
        if self.input_stream:
            self.input_stream.stop_stream()
            self.input_stream.close()
        
        if self.output_stream:
            self.output_stream.stop_stream()
            self.output_stream.close()
        
        # Ждем завершения потока обработки
        if hasattr(self, 'processing_thread'):
            self.processing_thread.join(timeout=1.0)
        
        print("Обработка аудио остановлена")

    def cleanup(self):
        """Очистка ресурсов"""
        self.stop()
        if self.audio:
            self.audio.terminate()
        print("Ресурсы очищены")

def main():
    """Основная функция"""
    print("=== Аудио обработка с циклическим буфером ===")
    
    # Создаем экземпляр аудио буфера
    audio_buffer = AudioBuffer(buffer_size=48000, sample_rate=44100, chunk_size=1024)
    
    try:
        # Запускаем обработку
        if audio_buffer.start():
            print("\nОбработка запущена. Нажмите Ctrl+C для остановки...")
            
            # Основной цикл
            while True:
                time.sleep(0.1)
                
                # Показываем статистику
                if len(audio_buffer.circular_buffer) > 0:
                    print(f"\rБуфер: {len(audio_buffer.circular_buffer)}/{audio_buffer.buffer_size} отсчетов", end="")
        
    except KeyboardInterrupt:
        print("\n\nПолучен сигнал остановки...")
    
    finally:
        # Очищаем ресурсы
        audio_buffer.cleanup()
        print("Программа завершена")

if __name__ == "__main__":
    main()
