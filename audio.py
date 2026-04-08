import sounddevice as sd
from scipy.io.wavfile import write
import tempfile
import os
import numpy as np
import keyboard
from faster_whisper import WhisperModel

class AudioInterceptor:
    """Módulo STT asíncrono. Graba hasta que se presione la barra espaciadora."""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        
        print("🧠 Inicializando oídos de Whisper (un momento, por favor)...")
        try:
            self.stt_model = WhisperModel("base", device="cpu", compute_type="int8")
            print("✅ Oídos listos.")
        except Exception as e:
            print(f"❌ Error al cargar Whisper: {e}")

    def record_and_transcribe(self) -> str:
        print("\n🎙️ JARVIS está escuchando... (Presiona la BARRA ESPACIADORA para detener la grabación)")
        
        audio_chunks = []
        
        # Esta función "callback" se ejecuta en segundo plano capturando pedacitos de audio
        def callback(indata, frames, time, status):
            if status:
                print(status, flush=True)
            audio_chunks.append(indata.copy())

        # Abrimos el micrófono en modo flujo continuo (Stream)
        stream = sd.InputStream(samplerate=self.sample_rate, channels=1, dtype='int16', callback=callback)
        
        with stream:
            # 🛑 Magia de Ingeniería: Congelamos el programa aquí hasta escuchar el "Espacio".
            # El suppress=True evita que el espacio se escriba accidentalmente en tu terminal.
            keyboard.wait('space', suppress=True)
            
        print("✅ Grabación detenida. Transcribiendo...")

        if not audio_chunks:
            return ""
            
        # Unimos todos los pedacitos de audio en una sola pista continua
        recording = np.concatenate(audio_chunks, axis=0)

        # Guardar archivo temporal
        temp_fd, temp_path = tempfile.mkstemp(suffix='.wav')
        os.close(temp_fd) 
        
        try:
            write(temp_path, self.sample_rate, recording)

            # Transcribimos
            segments, info = self.stt_model.transcribe(temp_path, beam_size=5, language="es")
            
            texto_final = ""
            for segment in segments:
                texto_final += segment.text
            
            return texto_final.strip()
            
        except Exception as e:
            print(f"❌ Error en la transcripción: {e}")
            return ""
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)