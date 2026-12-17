# My Blog

Hugo + Cloudflare(도메인·호스팅) 기반 미니멀 블로그.
테마는 [hugo-xmin](https://github.com/yihui/hugo-xmin) (`themes/hugo-xmin`에 파일째 복사해 둠, submodule 아님).

```
hugo.toml                      사이트 설정 (제목, 메뉴, 푸터, 수식 설정)
themes/hugo-xmin/              테마 원본 (직접 고치지 말고 아래 layouts/로 덮어쓰기)
layouts/list.html              글 목록 (메인: 최근 10개 / Posts: category별 묶음)
layouts/_partials/post-item.html     글 목록 한 줄 (날짜 + 제목)
layouts/_partials/head_custom.html   <head>에 추가: custom.css, description, RSS 링크
layouts/_partials/foot_custom.html   푸터에 추가: 코드 복사 버튼 스크립트
layouts/_markup/render-passthrough.html   수식 -> MathML 변환
static/css/custom.css          테마 위에 덧붙이는 스타일 (복사 버튼)
static/copy.js                 코드 블록 복사 버튼
content/                       글은 여기에 마크다운으로
build.sh, wrangler.jsonc       Cloudflare 배포용
```

테마 파일을 바꾸고 싶으면 `themes/hugo-xmin/layouts/`의 같은 경로로 `layouts/`에 파일을 만들면 그게 우선 적용됨.

Hugo 0.146 이상 필요 (새 템플릿 구조, `try` 함수 사용).

---

## 1. 로컬에서 실행

**Hugo 설치**
- Windows: `winget install Hugo.Hugo.Extended`
- macOS: `brew install hugo`
- 설치 확인: `hugo version`

**미리보기**
```bash
hugo server
```
브라우저에서 http://localhost:1313 접속. 파일 저장하면 자동 새로고침됨.
`draft = true`인 글까지 보려면 `hugo server -D`.

**새 글 쓰기**
```bash
hugo new content posts/my-first-post/index.md
```
만들어진 파일에서 `draft = true`를 `false`로 바꿔야 실제 사이트에 올라감.

글마다 폴더 하나(page bundle). 이미지는 같은 폴더에 넣고 파일 이름만 쓰면 됨.
```
content/posts/my-first-post/
├── index.md
└── cat.png      ← 글에서 ![설명](cat.png)
```

---

## 2. GitHub에 올리기

```bash
git init
git add .
git commit -m "init blog"
git branch -M main
git remote add origin https://github.com/<아이디>/<저장소이름>.git
git push -u origin main
```
`public/` 폴더는 빌드 결과물이라 올리지 않음 (`.gitignore`에 들어 있음).

---

## 3. Cloudflare에 배포 (Workers)

1. Cloudflare 대시보드 -> 오른쪽 위 **Add** -> **Workers**
2. **Connect GitHub** -> 블로그 저장소 선택 -> **Next**
3. 설정 화면에서
   - Project name: `wrangler.jsonc`의 `"name"`과 같게 (기본값 `my-blog`)
   - Build command: **비워두기**
   - Deploy command: `npx wrangler deploy` (기본값 그대로)
   - **Advanced settings** -> 변수 추가: `SKIP_DEPENDENCY_INSTALL` = `true`
4. **Deploy** -> 끝나면 `*.workers.dev` 주소로 접속해서 확인

이후로는 `git push`만 하면 자동으로 다시 빌드·배포됨.

`build.sh`의 `HUGO_VERSION`은 로컬 `hugo version`과 맞춰두는 게 좋음.

---

## 4. 도메인 연결

1. Cloudflare 대시보드 -> **Domain Registration** -> **Register Domains**에서 도메인 구매
2. **Workers & Pages** -> 블로그 프로젝트 -> **Settings** -> **Domains & Routes** -> **Add** -> **Custom domain** -> 산 도메인 입력
3. `hugo.toml`의 `baseURL`을 `https://내도메인/`으로 바꾸고 push

---

## 수식 쓰는 법

```markdown
인라인: $a^2 + b^2 = c^2$

블록:
$$
\sum_{n=1}^{\infty} \frac{1}{n^2} = \frac{\pi^2}{6}
$$
```

빌드할 때 MathML로 바뀌어서, 브라우저에서 JS나 CSS 없이 바로 표시됨.
수식 문법이 틀리면 빌드가 실패하면서 어느 파일 몇 번째 줄인지 알려줌.

본문에 그냥 달러 기호(가격 등)를 쓰고 싶으면 `\$`로 적기.
