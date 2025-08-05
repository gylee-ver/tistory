#!/usr/bin/env python3
"""
티스토리 로그인 시스템 설치 스크립트
"""
import subprocess
import sys
import os


def run_command(command):
    """명령어 실행"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"오류: {e.stderr}")
        return False


def main():
    print("🚀 티스토리 로그인 시스템 설정을 시작합니다...")
    
    # 가상환경 확인
    if sys.prefix == sys.base_prefix:
        print("⚠️  가상환경이 활성화되지 않았습니다.")
        print("가상환경 생성을 권장합니다:")
        print("python -m venv venv")
        print("source venv/bin/activate  # macOS/Linux")
        print("venv\\Scripts\\activate   # Windows")
        print()
    
    # 의존성 설치
    print("📦 의존성을 설치합니다...")
    if not run_command("pip3 install -r requirements.txt"):
        print("❌ 의존성 설치에 실패했습니다.")
        return False
    
    # 플레이라이트 브라우저 설치
    print("🌐 플레이라이트 브라우저들을 설치합니다...")
    browsers = ["webkit", "firefox", "chromium"]
    
    for browser in browsers:
        print(f"  - {browser} 설치 중...")
        if not run_command(f"python3 -m playwright install {browser}"):
            print(f"⚠️ {browser} 설치에 실패했습니다. 다른 브라우저를 시도합니다.")
        else:
            print(f"✅ {browser} 설치 완료")
    
    print("📦 브라우저 의존성을 설치합니다...")
    run_command("python3 -m playwright install-deps")
    
    # 브라우저 콘텍스트 디렉토리 생성
    context_dir = "./browser_context"
    if not os.path.exists(context_dir):
        os.makedirs(context_dir)
        print(f"📁 {context_dir} 디렉토리를 생성했습니다.")
    
    print("\n✅ 설정이 완료되었습니다!")
    print("🎉 이제 다음 명령어로 티스토리 로그인을 시작할 수 있습니다:")
    print("python tistory_login.py")


if __name__ == "__main__":
    main()