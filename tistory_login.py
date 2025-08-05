import os
import asyncio
import requests
from playwright.async_api import async_playwright
import json
from openai import OpenAI
from dotenv import load_dotenv
from serpapi import GoogleSearch
from urllib.parse import urlparse
import base64

# .env 파일 로드
load_dotenv()


class TistoryLogin:
    def __init__(self):
        self.context_path = "./browser_context/context.json"
        self.login_url = "https://www.tistory.com/"
        self.browser = None
        self.context = None
        self.page = None
    
    async def initialize_browser(self):
        """브라우저 초기화"""
        playwright = await async_playwright().start()
        
        # macOS에서 Chromium 크래시 문제가 있어서 WebKit(Safari) 우선 시도
        try:
            print("WebKit(Safari) 브라우저로 시작을 시도합니다...")
            self.browser = await playwright.webkit.launch(
                headless=False,
                slow_mo=300
            )
            print("✅ WebKit 브라우저가 성공적으로 시작되었습니다.")
        except Exception as e:
            print(f"WebKit 시작 실패: {e}")
            print("Firefox 브라우저로 시도합니다...")
            try:
                self.browser = await playwright.firefox.launch(
                    headless=False,
                    slow_mo=300
                )
                print("✅ Firefox 브라우저가 성공적으로 시작되었습니다.")
            except Exception as e2:
                print(f"Firefox 시작 실패: {e2}")
                print("기본 Chromium으로 최종 시도합니다...")
                self.browser = await playwright.chromium.launch(
                    headless=False,
                    slow_mo=300
                )
    
    async def create_new_context(self):
        """새로운 브라우저 콘텍스트 생성"""
        self.context = await self.browser.new_context()
        return self.context
    
    async def load_existing_context(self):
        """기존 브라우저 콘텍스트 로드"""
        if os.path.exists(self.context_path):
            try:
                self.context = await self.browser.new_context(storage_state=self.context_path)
                print("기존 브라우저 콘텍스트를 로드했습니다.")
                return True
            except Exception as e:
                print(f"기존 콘텍스트 로드 실패: {e}")
                return False
        return False
    
    async def save_context(self):
        """현재 브라우저 콘텍스트 저장"""
        if self.context:
            await self.context.storage_state(path=self.context_path)
            print("브라우저 콘텍스트가 저장되었습니다.")
    
    async def manual_login(self):
        """수동 로그인 프로세스"""
        print("수동 로그인을 시작합니다...")
        
        # 새로운 콘텍스트 생성
        await self.create_new_context()
        self.page = await self.context.new_page()
        
        # 티스토리 접속
        await self.page.goto(self.login_url)
        print("티스토리 홈페이지에 접속했습니다.")
        
        try:
            # "카카오계정으로 시작하기" 버튼 클릭
            start_button = await self.page.wait_for_selector('span.txt_login:has-text("카카오계정으로 시작하기")', timeout=10000)
            await start_button.click()
            print("'카카오계정으로 시작하기' 버튼을 클릭했습니다.")
            
            # 페이지 로드 대기
            await self.page.wait_for_load_state('networkidle')
            
            # "카카오계정으로 로그인" 버튼 클릭
            login_button = await self.page.wait_for_selector('span.txt_login:has-text("카카오계정으로 로그인")', timeout=10000)
            await login_button.click()
            print("'카카오계정으로 로그인' 버튼을 클릭했습니다.")
            
            print("\n" + "="*50)
            print("🔑 수동 로그인을 진행해주세요")
            print("="*50)
            print("1. 열린 브라우저 창에서 카카오 계정으로 로그인하세요")
            print("2. 로그인이 성공하면 티스토리 홈페이지로 이동됩니다")
            print("3. 로그인 완료 후 터미널로 돌아와서 Enter를 누르세요")
            print("🎯 Enter를 누르면 자동으로 로그인 성공으로 처리됩니다!")
            print("📁 브라우저 콘텍스트가 저장되어 다음번엔 자동 로그인됩니다!")
            print("="*50)
            
            # 사용자 입력 대기
            input("✅ 카카오 로그인 완료 후 Enter를 눌러주세요...")
            
            # Enter를 누르면 무조건 로그인 성공으로 처리
            print("🎯 로그인 완료로 인식합니다...")
            
            # 현재 상태 확인 (참고용)
            try:
                await self.page.wait_for_load_state('networkidle', timeout=3000)
                current_url = self.page.url
                print(f"현재 URL: {current_url}")
                
                try:
                    page_title = await self.page.title()
                    print(f"페이지 제목: {page_title}")
                except Exception:
                    print("페이지 제목을 가져올 수 없습니다.")
            except Exception:
                print("페이지 로드 상태를 확인할 수 없습니다.")
            
            # 무조건 성공으로 처리하고 콘텍스트 저장
            print("✅ 로그인이 성공적으로 완료되었습니다!")
            print("📁 브라우저 콘텍스트를 저장합니다...")
            
            try:
                await self.save_context()
                print("✅ 브라우저 콘텍스트가 저장되었습니다!")
                print("🔄 다음번 실행시 자동으로 로그인됩니다!")
            except Exception as e:
                print(f"⚠️ 콘텍스트 저장 중 오류: {e}")
                print("하지만 브라우저는 계속 유지됩니다.")
            
            return True
                
        except Exception as e:
            print(f"로그인 과정에서 오류가 발생했습니다: {e}")
            return False
    
    async def auto_login(self):
        """자동 로그인 (저장된 콘텍스트 사용)"""
        print("저장된 콘텍스트로 자동 로그인을 시도합니다...")
        
        # 기존 콘텍스트 로드
        if not await self.load_existing_context():
            print("저장된 콘텍스트가 없습니다. 수동 로그인을 먼저 진행해주세요.")
            return False
        
        self.page = await self.context.new_page()
        
        try:
            # 티스토리 접속
            await self.page.goto(self.login_url)
            await self.page.wait_for_load_state('networkidle')
            
            # 로그인 상태 확인
            current_url = self.page.url
            print(f"자동 로그인 테스트 URL: {current_url}")
            
            # 더 관대한 로그인 상태 확인
            if "login" not in current_url and "tistory.com" in current_url:
                try:
                    page_title = await self.page.title()
                    print(f"자동 로그인 테스트 페이지 제목: {page_title}")
                    
                    # 로그인 관련 키워드가 없으면 성공으로 간주
                    if "로그인" not in page_title and "login" not in page_title.lower():
                        print("✅ 자동 로그인이 성공했습니다!")
                        return True
                except Exception:
                    # 페이지 제목 확인 실패해도 URL 기준으로 성공 처리
                    print("✅ 자동 로그인이 성공했습니다!")
                    return True
            
            # 로그인 페이지로 리다이렉트된 경우 실패
            print("❌ 자동 로그인에 실패했습니다. 수동 로그인이 필요합니다.")
            return False
                
        except Exception as e:
            print(f"자동 로그인 중 오류가 발생했습니다: {e}")
            return False
    
    async def close(self):
        """브라우저 종료"""
        try:
            if self.page and not self.page.is_closed():
                await self.page.close()
        except Exception:
            pass
        
        try:
            if self.context:
                await self.context.close()
        except Exception:
            pass
        
        try:
            if self.browser:
                await self.browser.close()
                print("브라우저가 종료되었습니다.")
        except Exception:
            print("브라우저가 이미 종료되었습니다.")
    
    async def write_post(self, title, content, tags, image_path=None):
        """티스토리 글쓰기 자동화"""
        try:
            print("\n" + "="*50)
            print("✍️ 티스토리 글쓰기를 시작합니다...")
            print("="*50)
            
            # 1. 글쓰기 버튼 클릭
            print("📝 글쓰기 버튼을 찾고 있습니다...")
            
            # 현재 페이지 수 확인
            initial_pages = len(self.context.pages)
            print(f"현재 열린 페이지 수: {initial_pages}")
            
            write_button = await self.page.wait_for_selector('a.link_tab[href*="newpost"]', timeout=10000)
            
            # 버튼 속성 확인
            href = await write_button.get_attribute('href')
            target = await write_button.get_attribute('target')
            print(f"글쓰기 버튼 정보: href='{href}', target='{target}'")
            
            # 클릭 후 새 탭 감지
            if target == "_blank":
                print("새 탭에서 열릴 예정입니다...")
                # 새 탭 대기
                async with self.context.expect_page() as new_page_info:
                    await write_button.click()
                new_page = await new_page_info.value
                print("✅ 새 탭에서 글쓰기 페이지가 열렸습니다!")
                self.page = new_page  # 새 페이지로 전환
                await self.page.wait_for_load_state('networkidle')
            else:
                # 현재 탭에서 이동
                print("현재 탭에서 이동합니다...")
                await write_button.click()
                print("✅ 글쓰기 버튼을 클릭했습니다.")
                await self.page.wait_for_load_state('networkidle')
            
            # 현재 페이지 URL 확인
            current_url = self.page.url
            print(f"📍 현재 글쓰기 페이지 URL: {current_url}")
            
            # 글쓰기 페이지 확인
            if "/manage/newpost" not in current_url:
                print("❌ 글쓰기 페이지로 이동하지 못했습니다.")
                print(f"현재 URL: {current_url}")
                
                # 모든 페이지 확인
                all_pages = self.context.pages
                print(f"총 {len(all_pages)}개의 페이지가 열려있습니다:")
                
                for i, page in enumerate(all_pages):
                    page_url = page.url
                    print(f"  페이지 {i+1}: {page_url}")
                    
                    # manage/newpost가 포함된 페이지 찾기
                    if "/manage/newpost" in page_url:
                        print(f"✅ 글쓰기 페이지를 발견했습니다: {page_url}")
                        self.page = page
                        await self.page.bring_to_front()
                        break
                else:
                    print("❌ 글쓰기 페이지를 찾을 수 없습니다.")
                    return False
            
            print("✅ 글쓰기 페이지에 접속했습니다!")
            
            # 기본 에디터 모드로 진행 (마크다운 변환 생략)
            print("📝 기본 에디터 모드로 글을 작성합니다...")
            
            # 에디터 로딩 대기
            await asyncio.sleep(2)
            
            # 페이지 구조 확인 (간소화)
            print("🔍 페이지 요소를 확인합니다...")
            
            # 제목 입력 필드 확인
            title_fields = await self.page.query_selector_all('textarea, input[type="text"]')
            print(f"📝 총 {len(title_fields)}개의 입력 필드를 발견했습니다.")
            
            for i, field in enumerate(title_fields[:5]):
                try:
                    placeholder = await field.get_attribute('placeholder')
                    field_id = await field.get_attribute('id')
                    field_class = await field.get_attribute('class')
                    if placeholder or field_id:
                        print(f"  필드 {i+1}: id='{field_id}', placeholder='{placeholder}'")
                except:
                    pass
            
            # 2. 제목 입력
            print("📝 제목을 입력합니다...")
            title_input = await self.page.wait_for_selector('#post-title-inp', timeout=10000)
            await title_input.fill('')  # 기존 내용 지우기
            await title_input.type(title)  # 새 내용 입력
            print(f"✅ 제목 입력 완료: {title}")
            
            # 3. 내용 입력 (기본 에디터 모드)
            print("📄 내용을 입력합니다...")
            
            # 기본 에디터 모드용 셀렉터
            content_selectors = [
                'iframe[title="Rich Text Area"]', # TinyMCE iframe
                '.mce-edit-area iframe',          # MCE iframe
                '#content_ifr',                   # 일반적인 ID
                'textarea[name="content"]',       # 일반 content textarea
                '[contenteditable="true"]',       # contenteditable
                '.editor-content'                 # 일반적인 클래스
            ]
            
            content_inserted = False
            for selector in content_selectors:
                try:
                    print(f"🔍 내용 입력 시도: {selector}")
                    
                    if 'iframe' in selector:
                        # iframe 내부에 접근 (기본 에디터)
                        iframe = await self.page.wait_for_selector(selector, timeout=3000)
                        frame = await iframe.content_frame()
                        if frame:
                            body = await frame.wait_for_selector('body', timeout=3000)
                            
                            # focus 확실히 하고 안전하게 입력
                            await body.click()
                            await asyncio.sleep(0.5)
                            await body.fill('')
                            await asyncio.sleep(0.5)
                            
                            # 내용을 작은 덩어리로 나누어 천천히 입력
                            content_chunks = [content[i:i+150] for i in range(0, len(content), 150)]
                            for chunk in content_chunks:
                                await body.type(chunk, delay=5)
                                await asyncio.sleep(0.3)
                            
                            print("✅ iframe 내용 입력 성공")
                            content_inserted = True
                            break
                    else:
                        # 일반 요소에 입력 (마크다운 모드)
                        content_elem = await self.page.wait_for_selector(selector, timeout=3000)
                        
                        # focus 확실히 하고 안전하게 입력
                        await content_elem.click()
                        await asyncio.sleep(0.5)
                        await content_elem.fill('')
                        await asyncio.sleep(0.5)
                        
                        # 내용을 작은 덩어리로 나누어 천천히 입력
                        content_chunks = [content[i:i+150] for i in range(0, len(content), 150)]
                        for chunk in content_chunks:
                            await content_elem.type(chunk, delay=5)
                            await asyncio.sleep(0.3)
                        
                        print(f"✅ 내용 입력 성공: {selector}")
                        content_inserted = True
                        break
                except:
                    print(f"❌ {selector} 실패")
                    continue
            
            if not content_inserted:
                print("⚠️ 내용 입력에 실패했지만 계속 진행합니다.")
            
            # 내용 입력 후 제목 필드 검증 (내용이 제목으로 이동했는지 체크)
            await asyncio.sleep(1)
            try:
                title_check = await self.page.query_selector('#post-title-inp')
                if title_check:
                    current_title = await title_check.input_value()
                    if len(current_title) > len(title) + 100:  # 제목이 비정상적으로 길어졌다면
                        print("⚠️ 제목 필드에 본문 내용이 잘못 입력되었습니다. 제목을 복구합니다.")
                        await title_check.fill('')
                        await title_check.type(title)
                        print("✅ 제목 복구 완료")
            except:
                pass
            
            # 4. 이미지 삽입 (본문 작성 완료 후)
            if image_path and os.path.exists(image_path):
                print("🖼️ 본문 상단에 이미지를 삽입합니다...")
                try:
                    # 에디터 내용 영역으로 포커스 이동 후 커서를 최상단으로
                    print("🔍 에디터 최상단으로 이동합니다...")
                    
                    # iframe 에디터 내부로 접근
                    iframe = await self.page.wait_for_selector('.mce-edit-area iframe', timeout=5000)
                    frame = await iframe.content_frame()
                    if frame:
                        # JavaScript로 확실히 커서를 문서 시작점으로 이동
                        await frame.evaluate("""
                            // 에디터 body 요소 가져오기
                            const body = document.body;
                            
                            // 포커스 설정
                            body.focus();
                            
                            // 모든 텍스트 선택 해제
                            if (window.getSelection) {
                                window.getSelection().removeAllRanges();
                            }
                            
                            // 커서를 맨 앞으로 이동
                            const range = document.createRange();
                            const selection = window.getSelection();
                            
                            // body의 첫 번째 자식 노드의 시작점으로 range 설정
                            if (body.firstChild) {
                                range.setStart(body.firstChild, 0);
                                range.setEnd(body.firstChild, 0);
                            } else {
                                range.setStart(body, 0);
                                range.setEnd(body, 0);
                            }
                            
                            selection.removeAllRanges();
                            selection.addRange(range);
                            
                            // 스크롤도 맨 위로
                            body.scrollTop = 0;
                            window.scrollTo(0, 0);
                        """)
                        
                        await asyncio.sleep(1)
                        print("✅ JavaScript로 커서를 최상단으로 이동했습니다.")
                    
                    # 1. 이미지 드롭다운 버튼 클릭
                    print("🔍 이미지 드롭다운 버튼을 찾습니다...")
                    image_dropdown = await self.page.wait_for_selector('#mceu_0-open', timeout=5000)
                    await image_dropdown.click()
                    print("✅ 이미지 드롭다운 버튼 클릭 완료")
                    
                    # 잠시 대기
                    await asyncio.sleep(1)
                    
                    # 2. 사진 메뉴 클릭
                    print("🔍 사진 메뉴를 찾습니다...")
                    photo_menu = await self.page.wait_for_selector('#attach-image', timeout=5000)
                    await photo_menu.click()
                    print("✅ 사진 메뉴 클릭 완료")
                    
                    # 파일 선택 대기
                    await asyncio.sleep(1)
                    
                    # 3. 파일 업로드
                    print("📁 이미지 파일을 업로드합니다...")
                    # 절대 경로로 변환
                    absolute_path = os.path.abspath(image_path)
                    
                    # 파일 입력 필드에 파일 설정 (Finder가 자동으로 처리됨)
                    file_input = await self.page.wait_for_selector('input[type="file"]', timeout=5000)
                    await file_input.set_input_files(absolute_path)
                    print("✅ 이미지 파일 업로드 완료")
                    
                    # 업로드 처리 대기
                    await asyncio.sleep(3)
                    print("✅ 본문 상단 이미지 삽입 완료")
                        
                except Exception as e:
                    print(f"⚠️ 이미지 삽입 중 오류: {e}")
                    print("이미지 없이 계속 진행합니다.")
            else:
                print("⚠️ 이미지 파일이 없어 이미지 삽입을 건너뜁니다.")
            
            # 5. 태그 입력
            print("🏷️ 태그를 입력합니다...")
            tag_input = await self.page.wait_for_selector('#tagText', timeout=10000)
            
            for i, tag in enumerate(tags[:5]):  # 최대 5개
                await tag_input.fill('')  # 기존 내용 지우기
                await tag_input.type(tag)  # 새 태그 입력
                await self.page.keyboard.press('Enter')
                print(f"✅ 태그 {i+1} 입력: {tag}")
                await asyncio.sleep(0.5)
            
            # 6. 발행 버튼 클릭
            print("🚀 발행 버튼을 찾습니다...")
            
            # 여러 가능한 발행 버튼 시도
            publish_selectors = [
                '#publish-layer-btn',     # 완료 버튼
                '#publish-btn',           # 공개 발행 버튼
                'button:has-text("발행")',
                'button:has-text("완료")',
                'button:has-text("저장")',
                '[data-role="publish"]',
                '.btn-publish'
            ]
            
            published = False
            for selector in publish_selectors:
                try:
                    print(f"🔍 발행 버튼 시도: {selector}")
                    btn = await self.page.wait_for_selector(selector, timeout=5000)
                    await btn.click()
                    print(f"✅ {selector} 버튼 클릭 성공")
                    
                    # 잠시 대기
                    await asyncio.sleep(2)
                    
                    # 완료 버튼 클릭 후 대표 이미지 등록 및 최종 발행
                    if selector == '#publish-layer-btn':
                        print("📸 대표 이미지를 등록합니다...")
                        
                        # 대표 이미지 등록 시도
                        try:
                            if image_path and os.path.exists(image_path):
                                # 대표 이미지 파일 선택 버튼 찾기
                                thumbnail_input = await self.page.wait_for_selector('input[type="file"].inp_g', timeout=5000)
                                
                                # 절대 경로로 변환
                                absolute_path = os.path.abspath(image_path)
                                await thumbnail_input.set_input_files(absolute_path)
                                print("✅ 대표 이미지 등록 완료")
                                
                                # 대표 이미지 업로드 대기
                                await asyncio.sleep(3)
                            else:
                                print("⚠️ 대표 이미지 파일이 없어 건너뜁니다.")
                        except Exception as e:
                            print(f"⚠️ 대표 이미지 등록 중 오류: {e}")
                            print("대표 이미지 없이 계속 진행합니다.")
                        
                        # 최종 공개 발행 버튼 클릭
                        try:
                            final_publish = await self.page.wait_for_selector('#publish-btn', timeout=5000)
                            await final_publish.click()
                            print("✅ 최종 공개 발행 완료")
                        except Exception as e:
                            print(f"⚠️ 최종 발행 버튼 클릭 중 오류: {e}")
                    else:
                        # 다른 발행 버튼의 경우 추가 처리 없음
                        pass
                    
                    published = True
                    break
                except:
                    print(f"❌ {selector} 실패")
                    continue
            
            if not published:
                print("⚠️ 자동 발행에 실패했습니다. 수동으로 발행해주세요.")
            
            print("\n🎉 글 작성이 완료되었습니다!")
            return True
            
        except Exception as e:
            print(f"❌ 글쓰기 중 오류가 발생했습니다: {e}")
            import traceback
            traceback.print_exc()
            return False


class GPTWriter:
    """GPT를 활용한 자동 글 작성 클래스"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4o"  # 더 최신 모델로 업그레이드
        self.serpapi_key = os.getenv('SERPAPI_KEY')  # SerpAPI 키 추가
    
    def search_web(self, keyword, num_results=5):
        """웹검색을 통해 최신 정보 수집"""
        try:
            if not self.serpapi_key:
                print("⚠️ SERPAPI_KEY가 설정되지 않았습니다. 웹검색 없이 진행합니다.")
                return []
            
            # Google 검색 실행
            search = GoogleSearch({
                "q": keyword,
                "location": "South Korea",
                "hl": "ko",
                "gl": "kr",
                "num": num_results,
                "api_key": self.serpapi_key
            })
            
            results = search.get_dict()
            
            # 검색 결과에서 유용한 정보 추출
            search_info = []
            
            if "organic_results" in results:
                for result in results["organic_results"][:num_results]:
                    if "title" in result and "snippet" in result:
                        search_info.append({
                            "title": result["title"],
                            "snippet": result["snippet"],
                            "link": result.get("link", "")
                        })
            
            print(f"✅ 웹검색 완료: {len(search_info)}개 결과 수집")
            return search_info
            
        except Exception as e:
            print(f"⚠️ 웹검색 중 오류: {e}")
            return []
    
    async def generate_title(self, keyword):
        """키워드 기반 SEO 최적화 제목 생성"""
        prompt = f"""
당신은 티스토리 상위 1% 구글 애드센스 수익을 내는 SEO 전문 블로거입니다.

키워드: {keyword}

요구사항:
- 20자 이내의 간결한 제목
- SEO 상위 노출에 최적화
- 키워드를 자연스럽게 포함
- 클릭률을 높일 수 있는 매력적인 제목
- 광고 단가를 높일 수 있는 상업적 키워드 활용
- 제목에 큰따옴표("") 절대 사용 금지
- 제목에 ':' 절대 사용 금지
- 사용자 관점에서 작성

제목만 작성해주세요. 다른 설명은 불필요합니다.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"제목 생성 중 오류: {e}")
            return f"{keyword} 완벽 가이드"
    
    async def generate_content(self, keyword, title):
        """키워드와 제목 기반 SEO 최적화 본문 생성 (웹검색 포함)"""
        
        # 웹검색으로 최신 정보 수집
        print("🔍 최신 정보를 위한 웹검색을 실행합니다...")
        search_results = self.search_web(keyword)
        
        # 검색 결과를 텍스트로 변환
        latest_info = ""
        if search_results:
            latest_info = "최신 웹검색 정보:\n"
            for i, result in enumerate(search_results[:3], 1):
                latest_info += f"{i}. {result['title']}\n"
                latest_info += f"   {result['snippet']}\n\n"
        else:
            latest_info = "웹검색 결과 없음 - 일반적인 정보로 작성\n"
        
        prompt = f"""
당신은 티스토리 상위 1% 구글 애드센스 수익을 내는 SEO 전문 블로거입니다.

키워드: {keyword}
제목: {title}

{latest_info}

요구사항:
- 총 2,000자 분량의 글 작성 (공백 포함)
- 4개 섹션으로 구성하되, 각 섹션마다 명확한 소제목을 작성
- 각 섹션 약 500자씩
- SEO 키워드를 자연스럽게 배치
- 구글 애드센스 광고 단가를 높일 수 있는 내용
- 독자의 체류시간을 늘릴 수 있는 유용한 정보
- 위의 최신 웹검색 정보를 반드시 참고하여 정확하고 현재의 정보로 작성
- 최신 트렌드와 현황을 반영
- 구체적인 사실과 데이터를 포함하여 신뢰성 있는 내용 작성
- 제목에 큰따옴표("") 절대 사용 금지

소제목 작성 규칙:
- 소제목은 명확하고 구체적으로 작성 (예: "왜 {keyword}이 중요한가?", "{keyword} 선택법 가이드")
- 소제목은 독립된 한 줄로 작성하고, 그 아래 본문 내용 작성
- ### 등의 마크다운 기호 사용하지 않음
- 소제목 후 바로 줄바꿈하고 본문 시작

"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"본문 생성 중 오류: {e}")
            return f"""
{keyword}에 대해 알아보겠습니다.

오늘은 {keyword}의 핵심 포인트들을 상세히 살펴보겠습니다. 이 정보는 여러분에게 매우 유용할 것입니다.

{keyword}를 효과적으로 활용하는 방법과 실제 적용 사례들을 함께 다뤄보겠습니다. 실무에서 바로 사용할 수 있는 팁들을 제공해드립니다.

마지막으로 {keyword}의 미래 전망과 발전 방향에 대해서도 논의해보겠습니다. 지속적인 관심과 학습이 중요합니다.

이상으로 {keyword}에 대한 포스팅을 마무리하겠습니다. 궁금한 점이 있으시면 댓글로 남겨주세요.
"""
    
    async def generate_tags(self, keyword, title, content):
        """키워드, 제목, 내용 기반 SEO 태그 생성"""
        prompt = f"""
당신은 티스토리 상위 1% 구글 애드센스 수익을 내는 SEO 전문 블로거입니다.

키워드: {keyword}
제목: {title}
내용 요약: {content[:200]}...

요구사항:
- 정확히 5개의 태그 생성
- SEO 상위 노출에 최적화된 키워드
- 검색량이 높은 관련 키워드 포함
- 광고 단가가 높은 상업적 키워드 우선
- 쉼표로 구분하여 나열

예시 형식: 태그1, 태그2, 태그3, 태그4, 태그5

태그만 작성해주세요. 다른 설명은 불필요합니다.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.5
            )
            tags_text = response.choices[0].message.content.strip()
            tags = [tag.strip() for tag in tags_text.split(',')][:5]
            return tags
        except Exception as e:
            print(f"태그 생성 중 오류: {e}")
            return [keyword, f"{keyword}방법", f"{keyword}팁", f"{keyword}가이드", f"{keyword}추천"]
    
    async def generate_dalle_prompt(self, keyword, title, content):
        """GPT가 본문에 맞는 DALL-E 3 프롬프트를 생성"""
        prompt = f"""
당신은 실사 사진 전문가입니다. 주어진 글의 내용에 완벽하게 어울리는 현실적인 DALL-E 3 실사 이미지 프롬프트를 만들어주세요.

키워드: {keyword}
제목: {title}
본문 요약: {content[:300]}...

필수 요구사항:
- 100% 실사 사진 스타일 (photorealistic, high-resolution photography)
- 전문 카메라로 촬영한 듯한 퀄리티 (professional photography, DSLR quality)
- 키워드와 글의 핵심 내용을 시각적으로 표현
- 자연스러운 조명과 현실적인 텍스처 (natural lighting, realistic textures)
- 한국 문화와 정서가 자연스럽게 녹아든 실제 장면
- 클릭하고 싶은 매력적이고 현실적인 이미지
- 고해상도, 선명한 디테일 (ultra-high definition, sharp details)
- 가로형 비율 (16:9 landscape orientation)

반드시 포함해야 할 실사화 키워드:
"photorealistic", "high-resolution photography", "professional photography", "DSLR camera", "natural lighting", "realistic", "ultra-detailed"

DALL-E 3 실사 프롬프트만 영어로 작성해주세요. 다른 설명은 불필요합니다.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            dalle_prompt = response.choices[0].message.content.strip()
            print(f"✅ DALL-E 프롬프트 생성: {dalle_prompt[:50]}...")
            return dalle_prompt
        except Exception as e:
            print(f"DALL-E 프롬프트 생성 중 오류: {e}")
            return f"Photorealistic professional photography about {keyword}, high-resolution, DSLR camera, natural lighting, Korean style, realistic textures, ultra-detailed, 16:9 landscape"
    
    def generate_image(self, dalle_prompt):
        """DALL-E 3로 이미지 생성"""
        try:
            print("🎨 DALL-E 3로 이미지를 생성하고 있습니다...")
            
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=dalle_prompt,
                size="1792x1024",  # 가로형 고해상도
                quality="standard",
                n=1
            )
            
            image_url = response.data[0].url
            print("✅ DALL-E 3 이미지 생성 완료!")
            return image_url
            
        except Exception as e:
            print(f"이미지 생성 중 오류: {e}")
            return None
    
    def download_image(self, image_url, filename):
        """생성된 이미지를 로컬에 다운로드"""
        try:
            print("📥 이미지를 다운로드하고 있습니다...")
            
            response = requests.get(image_url)
            response.raise_for_status()
            
            # images 폴더 생성
            os.makedirs("images", exist_ok=True)
            file_path = f"images/{filename}"
            
            with open(file_path, 'wb') as file:
                file.write(response.content)
            
            print(f"✅ 이미지 다운로드 완료: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"이미지 다운로드 중 오류: {e}")
            return None
    
    async def generate_full_post(self, keyword):
        """키워드 기반 완전 자동 포스트 생성"""
        print(f"\n🤖 '{keyword}' 키워드로 GPT 글을 생성합니다...")
        
        # 1. 제목 생성
        print("📝 제목을 생성하고 있습니다...")
        title = await self.generate_title(keyword)
        print(f"✅ 제목: {title}")
        
        # 2. 본문 생성
        print("📄 본문을 생성하고 있습니다...")
        content = await self.generate_content(keyword, title)
        print(f"✅ 본문 생성 완료 ({len(content)}자)")
        
        # 3. 태그 생성
        print("🏷️ 태그를 생성하고 있습니다...")
        tags = await self.generate_tags(keyword, title, content)
        print(f"✅ 태그: {', '.join(tags)}")
        
        # 4. DALL-E 3 이미지 생성
        print("🎨 대표 이미지를 생성하고 있습니다...")
        dalle_prompt = await self.generate_dalle_prompt(keyword, title, content)
        image_url = self.generate_image(dalle_prompt)
        
        image_path = None
        if image_url:
            # 파일명에 안전한 문자만 사용
            safe_keyword = "".join(c for c in keyword if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_keyword = safe_keyword.replace(' ', '_')[:20]  # 20자 제한
            filename = f"{safe_keyword}_image.jpg"
            image_path = self.download_image(image_url, filename)
        
        if image_path:
            print(f"✅ 대표 이미지 준비 완료: {image_path}")
        else:
            print("⚠️ 이미지 생성에 실패했지만 글 작성을 계속 진행합니다.")
        
        return title, content, tags, image_path


async def main():
    tistory = TistoryLogin()
    
    try:
        # 브라우저 초기화
        print("브라우저를 초기화합니다...")
        await tistory.initialize_browser()
        print("브라우저가 성공적으로 시작되었습니다.")
        
        # 저장된 콘텍스트가 있는지 확인하고 자동 로그인 시도
        if os.path.exists(tistory.context_path):
            print("저장된 브라우저 콘텍스트를 발견했습니다.")
            auto_login_success = await tistory.auto_login()
            
            if auto_login_success:
                print("✅ 자동 로그인 완료! 브라우저를 확인해보세요.")
                print("브라우저 창에서 티스토리가 열렸습니다.")
                
                # 글쓰기 옵션 제공
                await handle_post_login_options(tistory)
            else:
                print("자동 로그인에 실패했습니다. 수동 로그인을 진행합니다.")
                await handle_manual_login(tistory)
        else:
            print("처음 실행입니다. 수동 로그인을 진행합니다.")
            await handle_manual_login(tistory)
            
    except KeyboardInterrupt:
        print("\n사용자가 프로그램을 중단했습니다.")
    except Exception as e:
        print(f"오류가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("프로그램을 종료합니다...")
        await tistory.close()


async def handle_manual_login(tistory):
    """수동 로그인 처리"""
    login_result = await tistory.manual_login()
    
    # manual_login은 이제 무조건 True를 반환함 (Enter 시 강제 성공 처리)
    await handle_post_login_options(tistory)


async def handle_post_login_options(tistory):
    """로그인 후 옵션 처리"""
    print("\n" + "="*50)
    print("🎯 로그인이 완료되었습니다! 다음 중 선택하세요:")
    print("="*50)
    print("1. 글쓰기 (수동 입력)")
    print("2. GPT 자동 글 작성 (키워드 입력)")
    print("3. 브라우저만 유지")
    print("4. 프로그램 종료")
    print("auto. 샘플 글 자동 작성 (즉시 테스트)")
    
    choice = input("\n선택 (1-4 또는 auto): ").strip()
    
    if choice == "1":
        # 수동 글쓰기 정보 입력받기
        print("\n📝 글쓰기 정보를 입력해주세요:")
        title = input("제목: ").strip()
        
        print("\n내용:")
        print("여러 줄 입력시 각 줄을 입력하고 Enter를 누르세요.")
        print("입력 완료시 빈 줄에서 Enter를 누르세요.")
        content_lines = []
        while True:
            line = input()
            if line == "":
                break
            content_lines.append(line)
        content = "\n".join(content_lines)
        
        print("\n태그 입력 (최대 5개, 쉼표로 구분):")
        tags_input = input("태그: ").strip()
        tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()][:5]
        
        # 글쓰기 실행
        success = await tistory.write_post(title, content, tags, None)
    
    elif choice == "2":
        # GPT 자동 글 작성
        print("\n🤖 GPT 자동 글 작성을 시작합니다!")
        keyword = input("키워드를 입력하세요: ").strip()
        
        if not keyword:
            print("❌ 키워드가 입력되지 않았습니다.")
            return
        
        try:
            # GPT 글 생성 + DALL-E 3 이미지 생성
            gpt_writer = GPTWriter()
            title, content, tags, image_path = await gpt_writer.generate_full_post(keyword)
            
            print(f"\n📋 생성된 글 정보:")
            print(f"제목: {title}")
            print(f"본문 길이: {len(content)}자")
            print(f"태그: {', '.join(tags)}")
            if image_path:
                print(f"이미지: {image_path}")
            
            # 바로 자동 발행 (이미지 포함)
            print("\n🚀 자동으로 발행을 시작합니다...")
            success = await tistory.write_post(title, content, tags, image_path)
        except Exception as e:
            print(f"❌ GPT 글 생성 중 오류: {e}")
            success = False
        
    elif choice == "auto":
        # 자동 샘플 글 작성
        print("\n🤖 자동으로 샘플 글을 작성합니다...")
        sample_title = "AI 자동화로 작성된 테스트 포스트"
        sample_content = """안녕하세요! 이것은 플레이라이트 자동화로 작성된 테스트 글입니다.

이 글은 다음과 같은 기능들을 테스트하기 위해 작성되었습니다:

1. 자동 로그인 시스템
2. 브라우저 콘텍스트 저장/로드
3. 티스토리 글쓰기 자동화
4. 다중 탭 처리

플레이라이트와 Python을 활용한 웹 자동화의 가능성은 무궁무진합니다.
앞으로 더 많은 기능들을 추가할 예정입니다!

감사합니다. 🤖"""
        
        sample_tags = ["자동화", "플레이라이트", "파이썬", "웹크롤링", "티스토리"]
        
        success = await tistory.write_post(sample_title, sample_content, sample_tags, None)
        
        if success:
            print("\n🎉 글 작성이 완료되었습니다!")
        else:
            print("\n❌ 글 작성에 실패했습니다.")
        
        # 브라우저 유지
        print("\n🎯 브라우저가 계속 유지됩니다.")
        print("작업을 마치면 터미널에서 Ctrl+C를 눌러 종료하세요.")
        
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\n브라우저를 종료합니다.")
    
    elif choice == "3":
        print("\n🎯 브라우저가 계속 유지됩니다.")
        print("작업을 마치면 터미널에서 Ctrl+C를 눌러 종료하세요.")
        
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\n브라우저를 종료합니다.")
    
    elif choice == "4":
        print("\n프로그램을 종료합니다.")
        return
    
    else:
        print("\n잘못된 선택입니다. 브라우저를 유지합니다.")
        await handle_post_login_options(tistory)


if __name__ == "__main__":
    asyncio.run(main())