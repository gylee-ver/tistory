#!/usr/bin/env python3
"""
티스토리 자동 글쓰기 예제
"""
import asyncio
from tistory_login import TistoryLogin


async def write_sample_post():
    """샘플 글을 자동으로 작성하는 예제"""
    tistory = TistoryLogin()
    
    try:
        # 브라우저 초기화
        print("브라우저를 초기화합니다...")
        await tistory.initialize_browser()
        
        # 자동 로그인
        if await tistory.auto_login():
            print("✅ 자동 로그인 성공!")
            
            # 샘플 글 정보
            title = "2025년 최신 트렌드 - AI와 웹 자동화"
            content = """<h2>2025년 주요 트렌드</h2>
<p>올해는 AI 기술과 웹 자동화가 주목받고 있습니다.</p>

<h3>1. AI 기술의 발전</h3>
<p>생성형 AI가 일상생활 깊숙이 스며들고 있습니다.</p>
<ul>
<li>ChatGPT, Claude 등의 언어모델</li>
<li>이미지 생성 AI</li>
<li>코딩 자동화</li>
</ul>

<h3>2. 웹 자동화</h3>
<p>Playwright, Selenium 등을 활용한 브라우저 자동화가 인기입니다.</p>

<blockquote>
<p>"자동화는 반복 작업을 줄이고 생산성을 높이는 핵심 기술입니다."</p>
</blockquote>

<p>이러한 기술들은 2025년에도 계속 발전할 것으로 예상됩니다.</p>"""
            
            tags = ["2025트렌드", "AI기술", "웹자동화", "생산성", "기술동향"]
            
            # 글쓰기 실행
            success = await tistory.write_post(title, content, tags)
            
            if success:
                print("🎉 샘플 글이 성공적으로 발행되었습니다!")
            else:
                print("❌ 글 작성에 실패했습니다.")
        else:
            print("❌ 로그인에 실패했습니다.")
    
    except Exception as e:
        print(f"오류가 발생했습니다: {e}")
    
    finally:
        await tistory.close()


async def interactive_post():
    """사용자 입력을 받아 글을 작성하는 예제"""
    tistory = TistoryLogin()
    
    try:
        # 브라우저 초기화 및 로그인
        await tistory.initialize_browser()
        
        if await tistory.auto_login():
            print("✅ 자동 로그인 성공!")
            
            # 사용자 입력
            print("\n📝 글쓰기 정보를 입력해주세요:")
            title = input("제목: ").strip()
            
            print("\n내용 (HTML 형식):")
            print("예: <h2>제목</h2><p>내용</p>")
            content = input("내용: ").strip()
            
            print("\n태그 (쉼표로 구분, 최대 5개):")
            tags_input = input("태그: ").strip()
            tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()][:5]
            
            # 글쓰기 실행
            success = await tistory.write_post(title, content, tags)
            
            if success:
                print("🎉 글이 성공적으로 발행되었습니다!")
                
                # 브라우저 유지 여부 확인
                keep = input("\n브라우저를 유지하시겠습니까? (y/n): ").strip().lower()
                if keep == 'y':
                    print("브라우저를 유지합니다. Ctrl+C로 종료하세요.")
                    try:
                        while True:
                            await asyncio.sleep(1)
                    except KeyboardInterrupt:
                        print("\n프로그램을 종료합니다.")
            else:
                print("❌ 글 작성에 실패했습니다.")
        else:
            print("❌ 로그인에 실패했습니다.")
    
    except Exception as e:
        print(f"오류가 발생했습니다: {e}")
    
    finally:
        await tistory.close()


async def main():
    """메인 실행 함수"""
    print("티스토리 자동 글쓰기 도구")
    print("="*30)
    print("1. 샘플 글 자동 작성")
    print("2. 직접 입력하여 글 작성")
    print("3. 종료")
    
    choice = input("\n선택 (1-3): ").strip()
    
    if choice == "1":
        await write_sample_post()
    elif choice == "2":
        await interactive_post()
    elif choice == "3":
        print("프로그램을 종료합니다.")
    else:
        print("잘못된 선택입니다.")


if __name__ == "__main__":
    asyncio.run(main())