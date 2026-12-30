# 콜로키움 포스터 팀 공유 안내

이 폴더에는 포스터 제작 지침, 확정된 제35회 포스터 PNG와 PDF, 로고 두 장, 해당 디자인을 재현하는 제작 코드가 들어 있습니다.

## 같은 ChatGPT 워크스페이스에서 공유

업로드와 공유가 허용된 워크스페이스에서는 **Plugins → Skills → Add → Upload from your computer**에서 스킬을 올립니다. 등록한 스킬의 **⋯ → Share**에서 동료나 그룹을 선택합니다. 동료는 **Shared with me** 또는 해당 워크스페이스의 공유 스킬 목록에서 **Install**을 선택합니다. 업로드 화면이 폴더를 요청하면 압축을 풀고 `artifact-template-colloquium` 폴더를 선택합니다.

[OpenAI의 ChatGPT 스킬 공유 안내](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## 팀원이 Codex에서 로컬로 사용

압축을 풀고 `artifact-template-colloquium` 폴더 전체를 팀 프로젝트의 `.agents/skills/` 아래에 둡니다. 프로젝트 구분 없이 개인적으로 쓰려면 사용자 홈의 `.agents/skills/` 아래에 둘 수 있습니다. Codex에서 해당 프로젝트를 열고 새 채팅에 `$artifact-template-colloquium`을 입력해 스킬을 선택합니다. 목록에 새 스킬이 보이지 않으면 Codex를 다시 시작합니다.

[OpenAI의 Codex 스킬 경로 안내](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## 새 포스터 요청 예시

> 콜로키움 포스터 스킬로 새 포스터를 만들어줘. 첨부한 사진 두 장과 아래 행사 정보를 사용하고, 결과를 PNG와 PDF로 만들어줘.

회차, 전체 주제, 일시, 장소와 주소, 사회자, 발표 순서·시간·제목·발표자·소속, 종합토론 시간, 주최 기관을 함께 전달하면 됩니다.

수록한 제작 코드는 Windows의 한양바탕 굵은 글꼴과 맑은 고딕, Python의 ReportLab과 Pillow를 기준으로 작업했습니다. Linux/Codex Cloud에서는 Noto CJK 한국어 글꼴로 자동 대체하며, 승인된 Windows 글꼴과 완전히 동일한 외관은 아니다. 저장소 루트의 `bash scripts/setup-cloud.sh`로 의존성을 준비할 수 있다. 같은 글꼴과 렌더링 환경에서 확인한 결과를 기준으로 삼으세요. 워크스페이스에 스킬을 공유하는 기능과 각 팀원의 Codex에 로컬 스킬을 설치하는 기능은 별개입니다.
