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
        
        #TODO: 보이스 ID 설정
        # 음성 ID (본인 복제 음성으로 교체 필요)
        self.voice_options = {
            "기본 1": "gWLMX7s6EEijE0AHt36u",
            "기본 2": "9jpYB2usro23c16jAsOV", 
            # "기본 한국어 (남성)": "Xb7hH8MSUJpSbSDYk0k2"
        }
        
        # 현재 선택된 음성
        self.current_voice_id = list(self.voice_options.values())[0]

        self.setup_gui()
    
    def setup_gui(self):
        self.root = tk.Tk()
        self.root.title("내 목소리 읽기")
        self.root.geometry("600x500")  # 🆕 [v1.5 수정됨] 창 크기 확대
        
        # 🆕 [v1.5 수정됨] 음성 선택 프레임
        voice_frame = tk.Frame(self.root)
        voice_frame.pack(pady=10)
        
        tk.Label(voice_frame, text="음성 선택:", font=("맑은 고딕", 12)).pack(side=tk.LEFT)
        
        # 🆕 [v1.5 수정됨] 음성 선택 라디오 버튼들
        self.voice_var = tk.StringVar(value=list(self.voice_options.keys())[0])
        for voice_name in self.voice_options.keys():
            tk.Radiobutton(
                voice_frame, text=voice_name, 
                variable=self.voice_var, value=voice_name,
                font=("맑은 고딕", 10), command=self.on_voice_change
            ).pack(side=tk.LEFT, padx=10)
        
        # 큰 텍스트 입력창
        self.text_area = scrolledtext.ScrolledText(
            self.root, height=12, font=("맑은 고딕", 12)  # 🆕 [v1.5 수정됨] 높이 조정
        )
        self.text_area.pack(padx=10, pady=10, fill="both", expand=True)
        
        # 🆕 [v1.5 수정됨] 버튼 프레임 (중앙 정렬)
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        # 재생 버튼 (크기 통일)
        self.play_btn = tk.Button(
            button_frame, text="▶ 재생하기", 
            font=("맑은 고딕", 14, "bold"),
            width=12, height=2, bg="#4CAF50", fg="white",  # 🔧 width 추가
            command=self.play_voice
        )
        self.play_btn.pack(side=tk.LEFT, padx=10)  # 🔧 간격 증가
        
        # 🆕 [v1.5 수정됨] 파일 저장 버튼 (크기 통일)
        self.save_btn = tk.Button(
            button_frame, text="💾 파일 저장", 
            font=("맑은 고딕", 14, "bold"),
            width=12, height=2, bg="#2196F3", fg="white",  # 🔧 width 추가
            command=self.save_to_file
        )
        self.save_btn.pack(side=tk.LEFT, padx=10)  # 🔧 간격 증가
        
        # 상태 표시
        self.status_label = tk.Label(self.root, text="텍스트를 입력하고 버튼을 누르세요")
        self.status_label.pack()
    
    def play_voice(self):
        text = self.text_area.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("경고", "텍스트를 입력하세요!")
            return
            
        self.status_label.config(text="음성 생성 중...")
        self.play_btn.config(state="disabled")
        
        threading.Thread(target=self.generate_and_play, args=(text,)).start()
    
    def on_voice_change(self):
        """🆕 [v1.5 수정됨] 음성 선택이 변경될 때 호출되는 함수"""
        selected_voice = self.voice_var.get()
        self.current_voice_id = self.voice_options[selected_voice]
        self.status_label.config(text=f"음성 변경: {selected_voice}")

    def save_to_file(self):
        """🆕 [v1.5 수정됨] 텍스트를 음성 파일로 저장하는 기능"""
        text = self.text_area.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("경고", "텍스트를 입력하세요!")
            return
            
        # 파일 저장 경로 선택
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")],
            title="음성 파일 저장"
        )
        
        if not file_path:
            return
            
        self.status_label.config(text="음성 파일 생성 중...")
        self.save_btn.config(state="disabled")
        
        threading.Thread(target=self.generate_and_save, args=(text, file_path)).start()
    
    def generate_and_save(self, text, file_path):
        """음성을 생성하여 파일로 저장"""
        try:
            audio_bytes = self._generate_audio(text)
            
            # 파일로 저장
            with open(file_path, 'wb') as f:
                f.write(audio_bytes)
            
            # [v1.1.01 수정됨] 메인 스레드에서 GUI 업데이트
            self.root.after(0, lambda: self.status_label.config(text=f"저장 완료: {file_path}"))
            self.root.after(0, lambda: messagebox.showinfo("완료", f"음성 파일이 저장되었습니다!\n{file_path}"))
            
        except Exception as e:
            # [v1.1.01 수정됨] 메인 스레드에서 에러 처리
            self.root.after(0, lambda: self._handle_error(e))
        finally:
            # [v1.1.01 수정됨] 메인 스레드에서 버튼 활성화
            self.root.after(0, lambda: self.save_btn.config(state="normal"))
        """텍스트를 음성으로 변환하고 재생하는 메인 함수"""
        try:
            audio = self._generate_audio(text)
            self._play_audio(audio)
            self.status_label.config(text="재생 완료")
        except Exception as e:
            self._handle_error(e)
        finally:
            self.play_btn.config(state="normal")
    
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
            voice_id=self.current_voice_id,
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