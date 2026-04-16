# Daytona Environment Feature Development

**
이 파일에는 개발 feature에 대한 목표와 구체적인 task 정의, 배경지식, 트러블슈팅 등 개발 진행 상황 전반을 기록하는 문서입니다.
세션이 다시 시작되어도 context를 잃지 않고 task를 속행할 수 있도록 진행상황과 배경지식에 업데이트 사항이 있을 때마다 이 문서를 업데이트 해야 합니다.
진행상황은 모두 빠짐없이 기록되도록 합니다.
진행 과정 중 발견되는 새로운 업데이트 내역이 기존 진행 상황과 충돌할 수 있기 때문에 발견시간 혹은 기록 시간을 반드시 남기고,
기존 내역과 충돌하는 부분에 대해 부연설명을 달아줍니다.
**

## 목표
mini-swe-agent에 swerex의 `DaytonaDeployment`를 활용한 `SwerexDaytonaEnvironment` 추가

## 환경 정보
- **Daytona Server**: v0.136.0 (Self-hosted)
- **Daytona Client SDK**: v0.136.0
- **swerex**: git submodule (수정 가능)
- **LLM**: 로컬 Docker litellm 서버 (포트 5006)
- **모델**: `gauss2-37b`

## 환경변수
```
DAYTONA_API_URL="http://localhost:3000/api"
DAYTONA_API_KEY="dtn_..."
```

## 진행상황

### Phase 1: 환경 구축
- [x] `.clinerules` 파일 생성
- [x] SWE-ReX git submodule 추가
- [x] Daytona git submodule 추가 (v0.136.0)
- [x] swerex editable install
- [x] daytona-sdk v0.136.0 설치

### Phase 2: 분석
- [x] daytona v0.136.0 API 분석
- [x] swerex와 daytona API 차이점 분석

### Phase 3: swerex 수정
- [x] `DaytonaDeploymentConfig`에 `api_url` 추가
- [x] `DaytonaDeployment._init_daytona()` 수정

### Phase 4: mini-swe-agent 구현
- [x] `swerex_daytona.py` 생성
- [x] `__init__.py`에 등록

### Phase 5: 검증
- [ ] 단위 테스트 (Mock)
- [x] 통합 테스트 (실제 서버) - ✅ 성공!
- [x] mini CLI 동작 확인 - ✅ 성공!

## 발견사항 및 업데이트

### 2026-04-10 (갱신)
- swerex의 `DaytonaDeployment`는 `target` 필드로 region(us, eu 등) 지정
- Self-hosted URL 지원을 위해 `api_url` 필드 추가 필요
- daytona-sdk v0.136.0과 swerex v1.4.0 간 API 차이 가능성 있음

### 2026-04-10 (계획 수정)
**계획 변경 사유:**
swerex repo의 마지막 릴리즈(v1.4.0, 25년 8월)가 나온 지 시간이 꽤 되었기 때문에,
swerex가 daytona에서 잘 실행되는지를 먼저 확인하는 게 우선임.
그렇지 않고 mini-swe-agent가 잘 돌아가는지를 한 번에 검증하려고 하면
문제가 발생했을 때 swerex 문제인지 SwerexDaytonaEnvironment 문제인지 구별하기 어려움.

**수정된 계획:**
1. swerex + daytona 동작을 먼저 확인 (DaytonaDeployment 직접 테스트)
2. 그 뒤에 SwerexDaytonaEnvironment 개발과 검증 진행

### Phase 5: 검증 (수정됨)
- [x] swerex DaytonaDeployment 직접 테스트 (우선) - 504 Gateway Timeout 에러 발생
- [ ] 에러 원인 분석 및 수정
- [ ] 단위 테스트 (Mock)
- [ ] 통합 테스트 (실제 서버)
- [ ] mini CLI 동작 확인

### 2026-04-10 (테스트 결과)
**DaytonaDeployment 테스트 결과:**
- ✅ Daytona sandbox 생성 성공: `f754be68-7ba1-4c01-8853-85c3f445c193`
- ❌ SWE Rex 서버 시작 실패: `504 Gateway Time-out`

**에러 분석:**
- `execute_session_command` 호출 시 nginx 게이트웨이에서 504 에러 발생
- 원인 추정: swerex의 `_get_command()`가 생성하는 명령이 너무 복잡/길어서 타임아웃
- 명령 구조: `timeout 900s bash -c 'swerex-server ... || ( apt-get update -y && apt-get install pipx -y && ... )'`

**다음 단계:**
1. `_get_command()` 간소화 검토
2. 혹은 이미지에 swerex 미리 설치된 이미지 사용

### 2026-04-13 (계획 재수정)
**계획 변경 사유:**
remote daytona 서버에서 504 타임아웃 문제가 발생하여, 로컬 docker compose로 배포한 daytona를 사용하기로 결정.

**새로운 계획:**
1. 로컬 머신에 docker compose로 배포한 daytona 사용 (http://localhost:3000/api)
2. runner 서버 내부에 접속하여 샌드박스 컨테이너 확인 가능 (docker-in-docker)
3. 샌드박스 내부에서 swerex 서버 실행이 정상적으로 되는지부터 확인
4. 정상 동작 확인 후 DaytonaDeployment, SwerexDaytonaEnvironment 순차 검증

### Phase 5: 검증 (2026-04-14 완료)
- [x] 로컬 Daytona 환경 확인 (docker compose 실행 확인)
- [x] 샌드박스 내부 swerex 서버 실행 테스트 (runner 서버 접속)
- [x] DaytonaDeployment 테스트 (로컬) - ✅ 성공!
- [x] SwerexDaytonaEnvironment 통합 테스트 - ✅ 성공!
- [x] mini CLI 동작 확인 - ✅ 성공! (환경 초기화 완료, 모델 설정 필요)

### 2026-04-13 (최종 성공!)
**통합 테스트 성공:**
- ✅ Sandbox 생성 성공
- ✅ swerex 서버 시작 성공 (0.55초)
- ✅ 명령 실행 성공 (echo, ls)
- ✅ Sandbox 삭제 성공

**구현 내용:**
1. `RemoteRuntimeConfig`에 `auth_header` 및 `extra_headers` 필드 추가
2. `RemoteRuntime`에서 다중 인증 헤더 지원
3. `DaytonaDeployment`에서 이중 인증 구현:
   - `X-Daytona-Preview-Token`: Proxy 인증용
   - `X-API-Key`: swerex 서버 인증용

### 2026-04-13 (Docker Pull Rate Limit 디버깅)
**새로운 문제 발생:**
- Docker Hub pull rate limit 문제 발생
- 사내 네트워크 환경에서 Docker Hub 개인 계정 credential 미설정 시
  회사 공통 트래픽에 docker pull 요청이 집계되어 rate limit 도달

**디버깅 진행:**
1. `getSourceRegistriesForDockerfile()` 함수에 로그 추가
2. API 서버 빌드 및 재배포
3. 로그 확인 결과:
   - ✅ Docker Hub credential 정상 조회 (`hasPassword=true`)
   - ✅ `Default Docker Hub registry: id=..., name=internal docker.io, url=docker.io`
   - ✅ Sandbox 생성 성공 (`FROM python:3.11-slim`)

**해결된 문제:**
1. ✅ Docker Hub credential이 PostgreSQL에서 정상적으로 조회됨
2. ✅ Sandbox 생성 시 credential이 Runner로 전달됨

**남은 문제:**
- ❌ Proxy 서버 OAuth 인증 필요
  - Preview URL을 통한 swerex 서버 접근 시 OAuth 인증 리다이렉트 발생
  - `X-Daytona-Preview-Token` 헤더만으로는 인증 부족
  - dex/auth OAuth 인증이 필요함

**다음 단계:**
1. swerex가 미리 설치된 Docker 이미지 빌드 또는 runtime_timeout 증가
2. SwerexDaytonaEnvironment 통합 테스트
3. mini CLI 동작 확인

### 2026-04-13 (API-Runner 인증 우회 구현) - ❌ 잘못된 접근, 롤백 완료
**문제점 발견 (2026-04-14):**
- Runner API는 외부에 직접 노출되지 않음
- 로컬 docker compose 환경은 예외적으로 runner endpoint가 접근 가능한 상태
- 실제 프로덕션 환경에서는 API 서버, Proxy 서버, SSH 서버 API만 노출됨
- Runner API 직접 접근은 **잘못된 접근 방식**이며 프로덕션에서 사용 불가

**롤백 완료 (2026-04-14):**
1. ✅ `DaytonaDeploymentConfig`에서 `runner_url`, `runner_api_key` 필드 제거
2. ✅ `DaytonaDeployment`에서 Runner API 직접 호출 메서드 제거
3. ✅ `SwerexDaytonaEnvironmentConfig`에서 `runner_url`, `runner_api_key` 필드 제거

### 2026-04-14 (OAuth 인증 문제 발견)
**테스트 결과:**
1. ✅ SDK를 통한 sandbox 생성, 세션 생성, 명령 실행 모두 정상 작동
2. ✅ swerex 서버 실행 성공 (`run_async=True`로 실행)
3. ✅ Preview URL 획득 성공
4. ❌ Proxy 서버를 통한 swerex 접근 시 OAuth 인증 리다이렉트 발생

**문제 원인:**
- Daytona proxy 서버는 OAuth 인증(dex)을 요구
- `X-Daytona-Preview-Token` 헤더만으로는 인증이 부족
- curl 요청 시 `localhost:5556/dex/auth`로 리다이렉트됨

**해결 방안:**
1. Proxy 서버 설정에서 OAuth 비활성화 또는 token-only 인증 지원 여부 확인
2. OAuth 토큰 획득 로직을 SDK 또는 swerex에 추가
3. API Key 기반 인증 등 다른 인증 방식 확인

**테스트 코드:**
```python
# SDK를 통한 명령 실행은 정상 작동
from daytona import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams
config = DaytonaConfig(api_url='http://localhost:3000/api', api_key='dtn_...')
daytona = AsyncDaytona(config)
sandbox = await daytona.create(params=CreateSandboxFromImageParams(image='python:3.12'))
await sandbox.process.create_session(session_id)
await sandbox.process.execute_session_command(session_id, SessionExecuteRequest(command='echo test', run_async=True))
```

### 2026-04-14 (Preview → Polling 방식 변경 계획)
**변경 사유:**
- Preview 기능이 OAuth 인증 문제로 정상 동작하지 않을 수 있음
- start() 메소드는 swerex 서버가 정상 실행되었는지만 확인하면 됨
- polling 방식이 더 안정적이고 검증된 접근 방식

**변경 내용:**
1. Preview URL 대신 sandbox 내부에서 직접 서버 상태 확인
2. `runAsync=True`로 swerex 서버 실행 후, 명령 상태 polling
3. sandbox 내부에서 `curl http://localhost:8000/health`로 서버 준비 확인
4. 서버가 준비되면 RemoteRuntime 연결 (localhost:8000 사용)

**구현 방식:**
```python
# start() 메소드 변경
async def start(self):
    # 1. sandbox 생성
    # 2. swerex 서버 실행 (runAsync=True)
    # 3. 서버 상태 polling (curl http://localhost:8000/health)
    # 4. RemoteRuntime 연결 (host=http://localhost:8000)
```

### 2026-04-13 (swerex 이미지 빌드 계획)
**다음 단계:**
1. Dockerfile.swerex로 swerex가 설치된 이미지 빌드
2. 로컬 Registry (registry:6000)에 push
3. 테스트 스크립트에서 이미지명 변경
4. 통합 테스트 진행

**이미지 빌드 명령어:**
```bash
# 이미지 빌드
docker build -t registry:6000/swerex-python:3.11 -f Dockerfile.swerex .

# Registry에 push
docker push registry:6000/swerex-python:3.11
```

## 검증 명령어
```bash
# 로컬 Docker Compose Daytona 환경에서 테스트 (runner_url 없이 API만 사용)
mini -c mini.yaml \
     -c environment.image="registry:6000/swerex-python:3.11" \
     --environment-class swerex_daytona \
     -m "openai/gauss2-37b" \
     -t "Create hello.txt with 'Hello Daytona'" \
     --yolo
```

**참고:** API-Runner 인증 문제가 해결되지 않은 상태에서는 프로덕션 환경에서 사용 불가

## 구현 완료 사항

### 1. swerex 수정
- `RemoteRuntimeConfig`: `auth_header`, `extra_headers` 필드 추가 ✅
- `RemoteRuntime`: 다중 인증 헤더 지원 ✅
- `DaytonaDeploymentConfig`: `api_url` 필드 추가 ✅
- `DaytonaDeployment`:
  - Self-hosted URL 지원 (`api_url`) ✅
  - 이중 인증 구현 (X-Daytona-Preview-Token + X-API-Key) ✅
- `DaytonaDeploymentConfig`: `runner_url`, `runner_api_key` 필드 ❌ (롤백 필요)
- Direct Runner API 액세스 ❌ (롤백 필요 - 프로덕션에서 사용 불가)

### 2. mini-swe-agent 구현
- `SwerexDaytonaEnvironment`: Daytona 샌드박스 환경 클래스 ✅
- `SwerexDaytonaEnvironmentConfig`: 환경 설정 (이미지, 타임아웃, 인증 등) ✅
- `__init__.py`: swerex_daytona 환경 등록 ✅
- `runner_url`, `runner_api_key` 설정 ❌ (롤백 필요)

### 3. Docker 이미지
- `Dockerfile.swerex`: swerex가 설치된 Python 3.11 이미지
- 로컬 Registry (registry:6000)에 push 완료

---

## Phase 6: Remote 환경 테스트 (2026-04-15)

### 테스트 환경
1. **로컬 Docker Compose** (`.local.env`) - ✅ 성공
2. **EC2 Docker Compose** (`.ec2.env`) - ❌ Preview URL DNS 문제
3. **EKS Kubernetes** (`.eks.env`) - ❌ Preview URL DNS 문제

### 상세 결과

#### 로컬 Docker Compose ✅
- Sandbox 생성: 성공
- swerex 서버 시작: 성공 (2.04초)
- Health check: 성공
- Preview URL 연결: 성공 (`http://8000-xxx.proxy.localhost:4000`)
- 명령 실행: 성공

#### EC2 Docker Compose ❌
- Sandbox 생성: 성공
- swerex 서버 시작: 성공 (19.32초 - pipx로 설치)
- Health check: 성공
- Preview URL 연결: **실패** - DNS 해석 불가
  - URL: `http://8000-xxx.proxy.hjn-daytona.dev-do.com:4000`
  - 에러: `Name or service not known`

#### EKS Kubernetes ❌
- Sandbox 생성: 성공
- swerex 서버 시작: 성공 (~20초 - pipx로 설치)
- Health check: 성공
- Preview URL 연결: **실패** - DNS 해석 불가
  - URL: `https://8000-xxx.proxy.hjn-exenv.datapharos.com`
  - 에러: `Name or service not known`

### 문제 원인
EC2와 EKS 환경 모두 **Preview URL의 와일드카드 DNS가 등록되지 않음**:
- EC2: `*.proxy.hjn-daytona.dev-do.com`
- EKS: `*.proxy.hjn-exenv.datapharos.com`

---

## Phase 7: Preview URL 인프라 구성 (2026-04-15)

### Preview 기능 분석
**정의**: Sandbox 내부 서비스를 외부에 노출하는 프록시 터널링 기능

**구조**:
```
외부 클라이언트 → Proxy Server (Preview URL) → Sandbox (swerex:8000)
```

**인증 메커니즘** (이중 인증):
1. `X-Daytona-Preview-Token`: Proxy 서버 인증용
2. `X-API-Key`: swerex 서버 인증용

### DNS 구성 작업

#### 1. 와일드카드 DNS 레코드 추가
**수정 파일**: `terraform/exenv-dev-apne2/000_main.tf`
```terraform
subdomains = [
  "dex",
  "harbor",
  "proxy",
  "pgadmin4",
  "*.proxy",  # Wildcard for Daytona Preview URLs
]
```

**생성된 DNS 레코드**:
```
*.proxy.hjn-exenv.datapharos.com → 43.202.238.8, 13.125.187.6, 43.201.156.69
```

#### 2. SSL 인증서 문제 발견
**문제**: ACM 인증서가 `*.proxy.hjn-exenv.datapharos.com` 패턴을 포함하지 않음

**해결**: ACM 인증서 SAN에 `*.proxy` 추가
- 수정 파일: `terraform/modules/common/011_network_acm.tf`
- `domain_san_prefixes` 리스트에 `"*.proxy"` 추가

**새 인증서**:
- ARN: `arn:aws:acm:ap-northeast-2:595829497815:certificate/6c9d11ce-b32f-4a0a-83a9-885ac6101aef`
- SANs: `*.hjn-exenv.datapharos.com`, `*.proxy.hjn-exenv.datapharos.com`

#### 3. Kubernetes Ingress 업데이트
- `singleton-alb-ingress` annotation에 새 인증서 ARN 적용

### 검증 결과
```bash
$ curl -v https://test.proxy.hjn-exenv.datapharos.com
* subject: CN=hjn-exenv.datapharos.com
* subjectAltName: host "test.proxy.hjn-exenv.datapharos.com" matched cert's "*.proxy.hjn-exenv.datapharos.com"
* SSL certificate verify ok.
```

---

## 현재 상태 요약

### ✅ 완료된 작업
1. 로컬 Docker Compose 환경에서 완벽하게 동작
2. Remote 환경 DNS 와일드카드 레코드 생성 완료
3. SSL 인증서 와일드카드 SAN 추가 완료
4. Kubernetes Ingress 인증서 업데이트 완료

### 📋 남은 작업
1. Remote 환경(EC2, EKS)에서 Preview URL 테스트
2. mini-swe-agent 통합 테스트 (Remote 환경)
3. 단위 테스트 (Mock)

### 🔧 인프라 구성 완료
- **DNS**: `*.proxy.hjn-exenv.datapharos.com` → ALB
- **SSL**: 와일드카드 인증서 적용 완료
- **Preview URL 패턴**: `https://{port}-{sandbox_id}.proxy.hjn-exenv.datapharos.com`

---

## Phase 8: hjn-exenv 환경 테스트 결과 (2026-04-15 14:58)

### 테스트 결과
```
✅ Sandbox 생성 성공: 8179a0f9-d397-45ce-b4d3-e841cc4b7223
❌ swerex 서버 연결 실패: OAuth 인증 리다이렉트
```

### 에러 분석
**문제**: Preview URL을 통한 swerex 서버 접근 시 dex OAuth 인증 페이지로 리다이렉트
```
URL: https://dex.hjn-exenv.datapharos.com/dex/auth/local/login?back=&state=...
Error: 200, message='Attempt to decode JSON with unexpected mimetype: text/html; charset=utf-8'
```

**원인**:
- `X-Daytona-Preview-Token` 헤더만으로는 Proxy 서버 인증이 부족
- Proxy 서버가 dex OAuth 인증을 요구
- swerex의 health check 요청이 OAuth 로그인 페이지로 리다이렉트됨

### 해결 방안

#### 옵션 1: Polling 방식으로 변경 (권장)
Preview URL 대신 sandbox 내부에서 직접 서버 상태 확인:
1. `runAsync=True`로 swerex 서버 실행
2. sandbox 내부에서 `curl http://localhost:8000/health`로 서버 준비 확인
3. 서버 준비되면 RemoteRuntime 연결

#### 옵션 2: Proxy 서버 설정 변경
- OAuth 비활성화 또는 token-only 인증 지원 여부 확인
- Daytona Proxy 서버 설정 파일 수정 필요

#### 옵션 3: OAuth 토큰 획득 로직 추가
- dex OAuth 인증 플로우 구현
- swerex 또는 SDK에 OAuth 토큰 획득 로직 추가

### swerex 서버 실행 검증 결과 (2026-04-15 16:42)
**테스트 결과:**
```
✅ Sandbox 생성 성공
✅ swe-rex 설치 성공 (pip install swe-rex)
✅ swerex 서버 실행 성공
   - INFO: Uvicorn running on http://0.0.0.0:8000
   - 서버 프로세스 정상 실행 중 (exit_code=None)
❌ Health check 명령 실행 실패
   - run_async=True: 명령 완료되지 않음 (exit_code=None)
   - run_async=False: "Failed to execute session command"
```

**원인 분석 (2026-04-15 17:10):**
1. **서버 실행 커맨드가 계속 실행 중**: `swerex-remote`는 서버 프로세스이므로 종료되지 않고 계속 실행됨
2. **같은 세션에서 다른 명령 실행 시 차단**: Daytona SDK의 세션 관리 방식에서 하나의 세션에 실행 중인 비동기 명령이 있으면, 다른 명령 실행이 차단됨
3. **Health check와 별개가 아님**: 서버 실행과 health check가 같은 세션에서 실행되어 충돌 발생

**로컬 vs EKS 환경 차이:**
| 환경 | swerex 서버 실행 | Health check |
|------|------------------|--------------|
| 로컬 Docker Compose | 성공 | 성공 |
| EKS Kubernetes | 성공 | 실패 (`exit_code=None`) |

**해결 방안: 별도 세션 사용**
```python
# swerex 서버 실행용 세션
await sandbox.process.create_session("server-session")
await sandbox.process.execute_session_command("server-session", start_cmd, run_async=True)

# health check용 별도 세션
await sandbox.process.create_session("health-session")
health_response = await sandbox.process.execute_session_command("health-session", health_cmd, run_async=False)
```

**결론:**
- **swerex 서버는 sandbox 내에서 정상 실행됨을 확인**
- Health check는 **별도 세션**을 사용하여 구현 필요

### 별도 세션 검증 결과 (2026-04-15 17:16)
**테스트 결과:**
```
✅ 별도 세션 사용 성공: health check 명령이 실행되고 결과 반환됨
✅ swerex 서버 실행 성공: INFO: Uvicorn running on http://0.0.0.0:8000
❌ 인증 문제: HTTP Error 401: Unauthorized
```

**분석:**
- `swerex-remote --auth-token {token}`으로 서버 실행
- health check에 `Authorization: Bearer {token}` 헤더 추가
- 여전히 401 Unauthorized 에러 발생
- swerex의 인증 헤더 형식이 다를 수 있음 (예: `X-API-Key` 대신 `Authorization` 사용)

**해결 방안:**
1. swerex 소스 코드에서 인증 방식 확인 필요
2. 또는 인증 없이 서버 실행 (`--auth-token` 없이) 후 health check

### Health Check 인증 문제 해결 완료 (2026-04-15 17:24)
**테스트 결과:**
```
✅ Sandbox 생성 성공: 118a78d7-b9cc-4ab6-87ab-2a4d9475282a
✅ swe-rex 설치 성공 (pip install swe-rex)
✅ swerex 서버 실행 성공 (swerex-remote --port 8000 --auth-token xxx)
✅ Health check 성공: HTTP 200 (두 번째 시도에서 성공)
```

**해결된 문제:**
1. **세션 차단 문제**: 별도 세션 사용으로 해결
   - `server-session`: swerex 서버 실행용
   - `health-session`: health check용
2. **401 Unauthorized**: `X-API-Key` 헤더 사용으로 해결
   - swerex는 `Authorization: Bearer`가 아닌 `X-API-Key` 헤더 사용
3. **404 Not Found**: `/is_alive` 엔드포인트 사용으로 해결
   - swerex는 `/health`가 아닌 `/is_alive` 엔드포인트 사용

**최종 Health Check 명령어:**
```python
health_cmd = f"python -c \"import urllib.request; req = urllib.request.Request('http://localhost:{port}/is_alive', headers={{'X-API-Key': '{auth_token}'}}); r = urllib.request.urlopen(req); print(r.status)\""
```

### 다음 단계
1. ✅ swerex 인증 방식 확인 (소스 코드 분석) - `X-API-Key` 헤더 사용
2. ✅ Health check 인증 문제 해결 - 별도 세션 + 올바른 헤더 + 올바른 엔드포인트
3. [ ] swerex `DaytonaDeployment.start()` 메서드를 polling 방식으로 변경
4. [ ] RemoteRuntime 연결 방식 변경 (Preview URL → sandbox 내부)

---

## Phase 9: Preview URL OAuth 문제 확인 (2026-04-15 17:29)

### 문제 요약
**swerex 서버는 sandbox 내에서 정상 실행되지만, Preview URL을 통한 외부 접근이 OAuth 인증으로 차단됨**

### 테스트 결과
```
✅ Sandbox 생성 성공
✅ swerex 서버 실행 성공 (sandbox 내부)
✅ Health check 성공 (sandbox 내부, 별도 세션 사용)
❌ Preview URL 연결 실패 - OAuth 리다이렉트
```

### 에러 분석
```
Error: 200, message='Attempt to decode JSON with unexpected mimetype: text/html; charset=utf-8'
URL: https://dex.hjn-exenv.datapharos.com/dex/auth/local/login?back=&state=...
```

**원인:**
- `X-Daytona-Preview-Token` 헤더만으로는 Proxy 서버 인증이 부족
- Proxy 서버가 dex OAuth 인증을 요구
- RemoteRuntime의 HTTP 요청이 OAuth 로그인 페이지로 리다이렉트됨

### 해결 방안

#### 옵션 1: SDK 기반 Runtime 구현 (권장)
Preview URL 대신 Daytona SDK의 명령 실행 기능을 사용:
```python
# RemoteRuntime 대신 SDK 기반 런타임
class DaytonaRuntime:
    async def run(self, command: str) -> CommandOutput:
        # SDK를 통해 sandbox 내에서 명령 실행
        return await self._sandbox.process.execute_session_command(
            self._session_id,
            SessionExecuteRequest(command=command, run_async=False)
        )
```

**장점:**
- OAuth 문제 완전히 우회
- SDK 인증만으로 충분
- 로컬/리모트 환경 모두 동작

**단점:**
- swerex의 기존 RemoteRuntime 아키텍처 변경 필요
- HTTP 기반 API 대신 SDK 명령 실행 사용

#### 옵션 2: Proxy 서버 설정 변경
- OAuth 비활성화 또는 token-only 인증 지원
- Daytona Proxy 서버 설정 파일 수정 필요
- 인프라 변경 권한 필요

#### 옵션 3: OAuth 토큰 획득 로직 추가
- dex OAuth 인증 플로우 구현
- swerex 또는 SDK에 OAuth 토큰 획득 로직 추가
- 복잡도 증가

### 권장 접근
**옵션 1 (SDK 기반 Runtime)** 구현 권장

이유:
1. OAuth 문제를 근본적으로 해결
2. 인프라 변경 불필요
3. 로컬/리모트 환경 모두 동작
4. swerex 서버가 sandbox 내에서 이미 정상 동작 중

---

## Phase 10: SDK 기반 Runtime 구현 (2026-04-15 17:36)

### 접근 방식
Preview URL 대신 Daytona SDK의 명령 실행 기능을 사용하여 sandbox 내부의 swerex 서버와 통신

### 아키텍처
```
기존: 클라이언트 → Preview URL (OAuth 문제) → Sandbox (swerex)
변경: 클라이언트 → Daytona API → Sandbox 내부 curl → swerex
```

### 구현 계획

#### 1. `DaytonaRuntime` 클래스 구현
- `AbstractRuntime` 상속
- SDK 명령 실행으로 swerex API 호출
- JSON 직렬화/역직렬화 처리

#### 2. 주요 메서드
```python
class DaytonaRuntime(AbstractRuntime):
    async def run(self, command: str, **kwargs) -> CommandOutput:
        # sandbox 내부에서 curl로 swerex API 호출
        pass
    
    async def read_file(self, path: str) -> str:
        pass
    
    async def write_file(self, path: str, content: str) -> None:
        pass
    
    async def is_alive(self) -> IsAliveResponse:
        pass
```

#### 3. `DaytonaDeployment` 수정
- `RemoteRuntime` → `DaytonaRuntime`으로 변경
- Preview URL 관련 코드 제거
- sandbox 내부 health check 유지

### 구현 파일
1. `swerex/runtime/daytona.py` - DaytonaRuntime 클래스
2. `swerex/deployment/daytona.py` - DaytonaDeployment 수정

### 장점
- OAuth 문제 완전히 우회
- SDK 인증만으로 충분
- 로컬/리모트 환경 모두 동작
- 이미 검증된 방식 (health check 성공)

---

## Phase 11: SDK 기반 Runtime 구현 완료 (2026-04-15 18:14)

### 구현 내용

#### 1. `DaytonaRuntime` 클래스 구현
**파일**: `swerex/runtime/daytona.py`

**핵심 기능**:
- `AbstractRuntime` 상속
- SDK 명령 실행으로 swerex API 호출
- Base64 인코딩으로 스크립트 전송 (shell escaping 문제 해결)
- HTTP 에러 처리 및 swerexception 추출

**주요 메서드**:
```python
class DaytonaRuntime(AbstractRuntime):
    async def _execute_request(self, endpoint, payload, method, timeout):
        # Python 스크립트를 base64로 인코딩하여 sandbox에서 실행
        # urllib로 swerex API 호출
        # HTTP 에러 및 swerexception 처리
        
    async def is_alive(self):
        # Health check (별도 세션 사용)
        
    async def execute(self, command):
        # 명령 실행
        
    async def read_file(self, request):
        # 파일 읽기
        
    async def write_file(self, request):
        # 파일 쓰기
```

#### 2. `DaytonaDeployment` 수정
**파일**: `swerex/deployment/daytona.py`

**변경 사항**:
- `RemoteRuntime` → `DaytonaRuntime`으로 변경
- Preview URL 관련 코드 제거
- SDK 기반 health check 유지
- 별도 세션 사용 (server-session, health-session, runtime-session)

### 테스트 결과 (2026-04-15 18:14)

```
Testing DaytonaDeployment:
  API URL: https://hjn-exenv.datapharos.com/api
  API Key: dtn_13b0546a921598cb...
  Image: python:3.11-slim

Starting deployment...
✅ Sandbox 생성 성공: 77ceb635-b56d-4a07-81fe-da5048d32cf0
✅ swerex 서버 시작 성공 (20.10초 - pipx로 설치)
✅ Health check 성공 (별도 세션 사용)
✅ Runtime 시작 성공 (0.17s)

Checking if runtime is alive...
  is_alive: is_alive=True message=''

Running a simple command...
  Result: stdout='Hello from Daytona!\n' stderr='' exit_code=0

Stopping deployment...
✅ Sandbox 삭제 성공
```

### 해결된 문제

#### 1. Preview URL OAuth 인증 문제
**문제**: Preview URL을 통한 swerex 서버 접근 시 dex OAuth 인증 페이지로 리다이렉트

**해결**: SDK 명령 실행으로 sandbox 내부에서 직접 swerex API 호출
```
기존: 클라이언트 → Preview URL (OAuth 문제) → Sandbox (swerex)
변경: 클라이언트 → Daytona API → Sandbox 내부 Python 스크립트 → swerex
```

#### 2. Shell Escaping 문제
**문제**: 복잡한 JSON payload를 shell 명령어로 전달 시 quote escaping 오류

**해결**: Python 스크립트를 base64로 인코딩하여 전송
```python
script_b64 = base64.b64encode(script_content.encode()).decode()
python_cmd = f"echo '{script_b64}' | base64 -d | python"
```

#### 3. 세션 차단 문제
**문제**: 같은 세션에서 실행 중인 비동기 명령이 있으면 다른 명령 실행이 차단됨

**해결**: 용도별 별도 세션 사용
- `server-session`: swerex 서버 실행용
- `health-session`: health check용
- `runtime-session`: SDK 기반 API 호출용

#### 4. swerex 인증 방식
**확인**: swerex는 `X-API-Key` 헤더 사용 (Authorization: Bearer 아님)
```python
req.add_header('X-API-Key', auth_token)
```

### 수정된 파일
1. `swerex/runtime/daytona.py` - DaytonaRuntime 클래스 (신규)
2. `swerex/deployment/daytona.py` - DaytonaDeployment 수정
3. `test_daytona_deployment.py` - 테스트 스크립트

### 다음 단계
1. [ ] SwerexDaytonaEnvironment 통합 테스트
2. [ ] mini CLI 동작 확인
3. [ ] 단위 테스트 (Mock)

