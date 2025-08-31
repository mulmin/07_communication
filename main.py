# main.py
import tkinter as tk
from tkinter import scrolledtext, messagebox
from elevenlabs.client import ElevenLabs
from elevenlabs import play
import threading
import os
from dotenv import load_dotenv

class VoiceTTS:
    def __init__(self):
        # 환경변수에서 API 키 로드
        load_dotenv()
        
        # ElevenLabs 클라이언트 초기화
        self.client = ElevenLabs(
            api_key=os.getenv("ELEVENLABS_API_KEY")
        )
        
        # 음성 ID (본인 복제 음성으로 교체 필요)
        self.VOICE_ID = "uyVNoMrnUku1dZyVEXwD"  # 여기에 본인 음성 ID 입력
        
        self.setup_gui()
    
    def setup_gui(self):
        self.root = tk.Tk()
        self.root.title("내 목소리 읽기")
        self.root.geometry("500x400")
        
        # 큰 텍스트 입력창
        self.text_area = scrolledtext.ScrolledText(
            self.root, height=15, font=("맑은 고딕", 12)
        )
        self.text_area.pack(padx=10, pady=10, fill="both", expand=True)
        
        # 큰 재생 버튼
        self.play_btn = tk.Button(
            self.root, text="▶ 재생하기", 
            font=("맑은 고딕", 16, "bold"),
            height=2, bg="#4CAF50", fg="white",
            command=self.play_voice
        )
        self.play_btn.pack(pady=10)
        
        # 상태 표시
        self.status_label = tk.Label(self.root, text="텍스트를 입력하고 재생 버튼을 누르세요")
        self.status_label.pack()
    
    def play_voice(self):
        text = self.text_area.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("경고", "텍스트를 입력하세요!")
            return
            
        self.status_label.config(text="음성 생성 중...")
        self.play_btn.config(state="disabled")
        
        threading.Thread(target=self.generate_and_play, args=(text,)).start()
    
    def generate_and_play(self, text):
        """텍스트를 음성으로 변환하고 재생하는 메인 함수"""
        try:
            audio = self._generate_audio(text)
            self._play_audio(audio)
            self.status_label.config(text="재생 완료")
        except Exception as e:
            self._handle_error(e)
        finally:
            self.play_btn.config(state="normal")
    
    def _generate_audio(self, text):
        """ElevenLabs API를 통해 텍스트를 음성으로 변환"""
        audio_generator = self.client.text_to_speech.convert(
            text=text,
            voice_id=self.VOICE_ID,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128"
        )
        
        # generator를 bytes로 변환
        audio_bytes = b''.join(audio_generator)
        return audio_bytes
    
    def _play_audio(self, audio):
        """생성된 음성을 Windows 기본 플레이어로 재생"""
        import tempfile
        import os
        import time
        
        # 임시 파일로 오디오 저장 (Windows 재생기가 읽을 수 있도록)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
            temp_file.write(audio)
            temp_path = temp_file.name
        
        # Windows 기본 미디어 플레이어로 재생
        os.startfile(temp_path)
        
        # 재생 완료 후 임시 파일 정리
        def cleanup_temp_file():
            time.sleep(5)  # 재생 완료 대기
            try:
                os.unlink(temp_path)
            except:
                pass  # 삭제 실패 시 무시
        
        # 별도 스레드에서 정리 작업 실행
        threading.Thread(target=cleanup_temp_file).start()
    
    def _handle_error(self, error):
        """오류 발생 시 처리"""
        error_msg = f"오류 발생: {str(error)}"
        self.status_label.config(text=error_msg)
        messagebox.showerror("오류", f"음성 생성에 실패했습니다:\n{str(error)}")
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = VoiceTTS()
    app.run()