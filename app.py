import json   # 파이썬 리스트, 딕셔너리를 JSON 글자로 바꿀 때 사용
from http.server import BaseHTTPRequestHandler, HTTPServer  # 요청 처리 틀, 서버 본체

items = [  # 학습 항목 여러 개를 담는 리스트
    {
        "id": 1,   # 항목번호, 하나씩 구분하는데 사용
        "type": "단어",   # 종류: 문법 / 문장 / 한자 / 단어  
        "japanese": "食べる",   # 한자 단어 그대로
        "reading": "たべる",   # 요미가나
        "meaning": "먹다",   # 한국어로 뜻
        "memo": "2그룹 동사",   # 메모
        "status": "완료"   # 상태(진행 중 / 완료)
        
    },
    {
        "id": 2,
        "type": "문법",
        "japanese": "～ことにする",   
        "reading": "～ことにする",  
        "meaning": "~하기로 정하다",   
        "memo": "내가 마음먹고 '~하기로 정하다'라는 의지·결정",   
        "status": "진행 중"   
    },
        {
        "id": 3,
        "type": "한자",
        "japanese": "結婚式",   
        "reading": "けっこんしき",  
        "meaning": "결혼식",   
        "memo": "명사",   
        "status": "진행 중"   
    }      
]

class Handler(BaseHTTPRequestHandler):  # 요청 처리 틀을 물려받아 내 처리 클래스를 만듦
    def do_GET(self):  # GET 요청이 오면 자동으로 실행되는 함수
        if self.path == "/items":   # 요청 주소가 /items 이면
            body = json.dumps(items, ensure_ascii=False).encode("utf-8")  # 리스트-> 글자-> 바이트
            self.send_response(200)  # 상태 코드: 200 성공
            self.send_header("Content-Type", "application/json; charset=utf-8")  # 헤더: 본문은 JSON형태
            self.end_headers()  # 헤더는 여기까지
            self.wfile.write(body)  # 본문: JSON을 보냄
            
        elif self.path.startswith("/items/"):  # 주소가 /items/ 로 시작하면 (예: /items/2)
            id_text = self.path.split("/")[2]  # "/items/2" → "2" (아직 글자)

            if not id_text.isdigit():  # 숫자로만 되어 있지 않으면 (예: abc)
                body = json.dumps({"error": "id는 숫자여야 합니다"}, ensure_ascii=False).encode("utf-8")  # 오류 이유를 JSON으로
                self.send_response(400)  # 400 잘못된 요청
                self.send_header("Content-Type", "application/json; charset=utf-8")  # 본문은 JSON
                self.end_headers()  # 헤더 끝
                self.wfile.write(body)  # 오류 이유 보내기
                return  # 여기서 함수 끝 (아래로 내려가지 않게)

            item_id = int(id_text)  # 글자 "2" → 숫자 2

            for item in items:  # 항목을 하나씩 꺼내서
                if item["id"] == item_id:  # 찾는 번호와 같으면
                    body = json.dumps(item, ensure_ascii=False).encode("utf-8")  # 그 항목 하나를 JSON으로
                    self.send_response(200)  # 200 성공
                    self.send_header("Content-Type", "application/json; charset=utf-8")  # 본문은 JSON
                    self.end_headers()  # 헤더 끝
                    self.wfile.write(body)  # 항목 보내기
                    return  # 찾았으니 끝

            body = json.dumps({"error": "학습 항목을 찾을 수 없습니다"}, ensure_ascii=False).encode("utf-8")  # 끝까지 못 찾았을 때
            self.send_response(404)  # 404 없음
            self.send_header("Content-Type", "application/json; charset=utf-8")  # 본문은 JSON
            self.end_headers()  # 헤더 끝
            self.wfile.write(body)  # 오류 이유 보내기
            
        else:   # 그밖의 주소이면    
            self.send_response(404)  # 상태 코드: 404 없음
            self.end_headers()   # 해더 끝 
        
server = HTTPServer(("localhost", 8001), Handler)  # 8001번 포트에서 Handler로 요청을 처리하는 서버
print("서버 시작: http://localhost:8001")  # 켜졌다는 안내 출력
server.serve_forever()  # 요청을 계속 기다림 (Ctrl + C로 끌 때까지)        