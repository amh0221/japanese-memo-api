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
    def send_json(self, status, data):  # 상태 코드와 보낼 데이터를 받아서 JSON으로 응답하는 함수
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")  # 데이터 → JSON 글자 → 바이트
        self.send_response(status)  # 받은 상태 코드 그대로
        self.send_header("Content-Type", "application/json; charset=utf-8")  # 본문은 JSON
        self.end_headers()  # 헤더 끝
        self.wfile.write(body)  # 본문 보내기

    def do_GET(self):  # GET 요청이 오면 자동으로 실행되는 함수
        if self.path == "/items":  # 요청 주소가 /items 이면
            self.send_json(200, items)  # 전체 목록을 200으로 보냄

        elif self.path.startswith("/items/"):  # 주소가 /items/ 로 시작하면 
            id_text = self.path.split("/")[2]  # "/items/2" → "2" (아직 글자)

            if not id_text.isdigit():  # 숫자로만 되어 있지 않으면 (예: abc)
                self.send_json(400, {"error": "id는 숫자여야 합니다"})  # 400과 오류 이유
                return  # 여기서 함수 끝 (아래로 내려가지 않게)

            item_id = int(id_text)  # 글자 "2" → 숫자 2

            for item in items:  # 항목을 하나씩 꺼내서
                if item["id"] == item_id:  # 찾는 번호와 같으면
                    self.send_json(200, item)  # 찾은 항목 하나를 200으로
                    return  # 찾았으니 끝

            self.send_json(404, {"error": "학습 항목을 찾을 수 없습니다"})  # 끝까지 못 찾으면 404

        else:  # 그 밖의 주소이면
            self.send_json(404, {"error": "없는 주소입니다"})  # 404와 오류 이유

    def do_POST(self):  # POST 요청이 오면 자동으로 실행되는 함수
        if self.path != "/items":  # /items 가 아니면
            self.send_json(404, {"error": "없는 주소입니다"})  # 404
            return  # 끝

        length = int(self.headers.get("Content-Length", 0))  # 본문 길이(바이트 수), 없으면 0
        raw = self.rfile.read(length)  # 본문을 그 길이만큼 읽음 (바이트)

        # ▼ 레슨 8-①: 깨진 JSON이면 400
        try:  # 아래 줄을 실행해 보고
            data = json.loads(raw)  # JSON 바이트 → 파이썬 딕셔너리
        except json.JSONDecodeError:  # JSON 형식이 깨져서 에러가 나면
            self.send_json(400, {"error": "JSON 형식이 올바르지 않습니다"})  # 400과 이유
            return  # 끝

        # ▼ 레슨 8-②: 필수 칸, 상태 값 확인
        required = ["type", "japanese", "meaning", "status"]  # 꼭 있어야 하는 칸 목록 (*필수)
        for key in required:  # 필수 칸을 하나씩 확인
            if not data.get(key):  # 칸이 없거나 빈 값이면
                self.send_json(400, {"error": f"{key}는 꼭 입력해야 합니다"})  # 어떤 칸이 빠졌는지 알려 줌
                return  # 끝

        if data["status"] not in ["진행 중", "완료"]:  # 정해진 상태 값이 아니면
            self.send_json(400, {"error": "status는 '진행 중' 또는 '완료'만 가능합니다"})  # 400
            return  # 끝
        # ▲ 여기까지 새로 추가

        new_id = 1  # 항목이 하나도 없으면 1번부터
        if items:  # 항목이 하나라도 있으면
            new_id = items[-1]["id"] + 1  # 마지막 항목 번호 + 1

        data["id"] = new_id  # 새 항목에 번호 붙이기 (*필수)
        items.append(data)  # 리스트 끝에 추가
        self.send_json(201, data)  # 201 생성됨 + 만든 항목 돌려주기

server = HTTPServer(("localhost", 8001), Handler)  # 8001번 포트에서 Handler로 요청을 처리하는 서버
print("서버 시작: http://localhost:8001")  # 켜졌다는 안내 출력
server.serve_forever()  # 요청을 계속 기다림 (Ctrl + C로 끌 때까지)