#!/usr/bin/env python3
"""
티스토리 로그인 시스템 사용 예제
"""
import asyncio
from tistory_login import TistoryLogin


async def example_basic_usage():
    """기본 사용 예제"""
    print("=== 기본 사용 예제 ===")
    
    tistory = TistoryLogin()
    
    try:
        await tistory.initialize_browser()
        
        # 자동 로그인 시도
        if await tistory.auto_login():
            print("자동 로그인 성공!")
            
            # 로그인 후 작업 예제
            await example_after_login(tistory)
            
        else:
            print("자동 로그인 실패. 수동 로그인을 진행합니다.")
            if await tistory.manual_login():
                print("수동 로그인 성공!")
                await example_after_login(tistory)
            else:
                print("로그인에 실패했습니다.")
    
    finally:
        await tistory.close()


async def example_after_login(tistory):
    """로그인 후 할 수 있는 작업들의 예제"""
    print("\n=== 로그인 후 작업 예제 ===")
    
    try:
        # 현재 페이지 정보 출력
        current_url = tistory.page.url
        title = await tistory.page.title()
        print(f"현재 페이지: {title}")
        print(f"URL: {current_url}")
        
        # 사용자 정보가 있는 영역 확인 (예시)
        try:
            # 실제 티스토리의 사용자 메뉴나 프로필 영역을 찾는 예제
            # 실제 구조에 맞게 셀렉터를 수정해야 할 수 있습니다
            user_menu = await tistory.page.query_selector('[data-role="menu"]')
            if user_menu:
                print("✅ 사용자 메뉴를 찾았습니다. 로그인 상태가 확인되었습니다.")
            else:
                print("⚠️ 사용자 메뉴를 찾을 수 없습니다.")
        except Exception as e:
            print(f"사용자 정보 확인 중 오류: {e}")
        
        # 추가적인 페이지 이동 예제
        print("\n다른 페이지로 이동해보겠습니다...")
        await tistory.page.goto("https://www.tistory.com/category")
        await tistory.page.wait_for_load_state('networkidle')
        print(f"카테고리 페이지로 이동: {await tistory.page.title()}")
        
    except Exception as e:
        print(f"로그인 후 작업 중 오류가 발생했습니다: {e}")


async def example_context_management():
    """브라우저 콘텍스트 관리 예제"""
    print("\n=== 브라우저 콘텍스트 관리 예제 ===")
    
    tistory = TistoryLogin()
    
    try:
        await tistory.initialize_browser()
        
        # 콘텍스트 존재 여부 확인
        import os
        if os.path.exists(tistory.context_path):
            print("✅ 저장된 브라우저 콘텍스트가 있습니다.")
            
            # 콘텍스트 로드 시도
            if await tistory.load_existing_context():
                print("✅ 브라우저 콘텍스트 로드 성공")
                
                # 테스트 페이지 생성
                tistory.page = await tistory.context.new_page()
                await tistory.page.goto("https://www.tistory.com/")
                
                print(f"페이지 로드 완료: {await tistory.page.title()}")
            else:
                print("❌ 브라우저 콘텍스트 로드 실패")
        else:
            print("❌ 저장된 브라우저 콘텍스트가 없습니다.")
            print("먼저 manual_login()을 실행해주세요.")
    
    finally:
        await tistory.close()


async def main():
    """메인 실행 함수"""
    print("티스토리 로그인 시스템 사용 예제를 시작합니다.\n")
    
    while True:
        print("\n다음 중 실행할 예제를 선택하세요:")
        print("1. 기본 사용 예제 (자동/수동 로그인)")
        print("2. 브라우저 콘텍스트 관리 예제")
        print("3. 종료")
        
        choice = input("\n선택 (1-3): ").strip()
        
        if choice == "1":
            await example_basic_usage()
        elif choice == "2":
            await example_context_management()
        elif choice == "3":
            print("예제를 종료합니다.")
            break
        else:
            print("잘못된 선택입니다. 1-3 중에서 선택해주세요.")


if __name__ == "__main__":
    asyncio.run(main())