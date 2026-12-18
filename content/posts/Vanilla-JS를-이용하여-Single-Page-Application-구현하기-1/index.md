+++
title = 'Vanilla JS를 이용하여 Single Page Application 구현하기 (1)'
date = 2025-02-13T16:42:12+09:00
category = 'Web & App Series'
draft = false
+++

### Single Page Application (SPA)
하나의 페이지를 사용하는 애플리케이션입니다.

SPA는 서버로부터 새로운 페이지를 가져오는 것이 아니라, 하나의 페이지에서 내용을 클라이언트에서 동적으로 변경하는 사용자 웹 앱을 의미합니다.

매번 새로운 페이지를 서버에서 전달해주지 않기 때문에 서버 부담이 줄어듭니다. 서버가 할 화면 구성도 클라이언트 측에서 진행합니다.

App 같은 자연스러운 사용자 경험을 제공할 수 있어, 많은 모던 웹사이트들이 사용 중입니다.

조금만 더 쉽게 설명하자면, html 하나를 클라이언트에서 로딩하고 나서, 필요한 부분만 교체하는 거예요.

다른 페이지로 넘어갈 때마다 새로운 html 페이지를 서버에서 제공받는 Multi Page Application 보다 효율성이 더욱 증가하겠죠?

현재는 Next.js 와 같은 Server Side Rendering을 차용하는 프레임워크가 주목받는 추세이긴 하지만, SPA만의 장점도 있는 것은 확실합니다. (SSR에 대해서는 추후에 다루도록 하겠습니다.)

이러한 SPA를 이용할 수 있는 프론트엔드 프레임워크에는 Angluar, React, Vue 가 있습니다.

제가 주로 사용하는 프레임워크는 React 이기 때문에, 이를 기반으로 적도록 할게요.

### React에서의 라우팅 방식
프론트엔드에서 페이지 이동 기능을 사용하고 싶다면, '라우팅'이라는 것을 이용할 것입니다.

사용자가 요청한 url에 따라 맞는 페이지를 보여주는 것이라고 생각하시면 됩니다.

리액트에서는 React-Route와 같은 라이브러리를 통해 하나의 페이지에서 렌더링 해주는 기능을 제공합니다.

리액트에서는 이런 식으로 라우팅을 구성할 수 있어요.

예를 들어, App.js라는 파일 안에 App 컴포넌트에 아래 코드와 같이 구성해 줍니다.

```javascript
const App = () => {
	return (
	<div className='App'>
		<BrowserRouter>
			<Header />
			<Routes>
				<Route path="/" element={<Main />}></Route>
				<Route path="/about/*" element={<About />}></Route>
			</Routes>
		</BrowserRouter>
	</div>
	);
};
```

메인으로 보일 App div 박스 내부에 Header와 Routes로 감싸진 Route들을 볼 수 있어요.

Route path에 적힌 url로 이동할 경우 element에 있는 컴포넌트를 화면에 보여주는 구조입니다.

앞에서 말씀드렸다시피, 하나의 페이지에서 url에 따라 다른 컴포넌트를 보여주는 SPA의 특징을 잘 살펴볼 수 있습니다.

### 상남자라면 프레임워크 따위는
저는 조금 더 로우 레벨에서 파해치기 위해, 프레임워크 없이 바닐라 JS로 SPA를 구현하는 프로젝트를 진행해 보기로 했습니다.

이렇게 공부하면 SPA와 자바스크립트의 이해가 더 넓어질 것 같아서 시작한 프로젝트였습니다.

SPA의 핵심 기능인 라우터를 바닐라 자바스크립트로 구현해 보도록 합시다.

두 가지를 만들어볼게요!

1. URL에 따라 다른 컴포넌트가 보이는 기능

2. 중첩 라우팅 (Nested Routing)

#### 1. URL에 따라 다른 컴포넌트가 보여지는 기능
우선 기본적인 HTML 구성을 해줍시다.

우리는 간단히 쇼핑몰 사이트를 만든다고 가정해 볼게요. (NO CSS)

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Single Page Application</title>
</head>
<body>
    <main class="App">
        <div class="nav-buttons">
            <button class="Home-button">Home</button>
            <button class="About-button">About</button>
            <button class="Products-button">Products</button>
        </div>
        <div class="content"></div> // 이 부분이 변하는 것!
    </main>
    <script type="module" src="main.js"></script>
</body>
</html>
```

![예시 쇼핑몰 화면!](img-01.png)

*예시 쇼핑몰 화면!*

이런 페이지를 만들 거예요.

상단에 내비게이션 버튼들이 있고, 이를 통해 페이지를 왔다 갔다 하는 기능(라우팅)을 진행한다고 보시면 됩니다.

제가 왔다 갔다 하는 기능이라고 말씀은 드렸지만, 정확히 말해서,

&lt;div class="content">&lt;/div> 이 부분이 URL에 따라 변하는 것이라고 생각해 주시면 됩니다!

제 구현 아이디어는 아래와 같습니다.

1. 각 페이지의 내용을 컴포넌트화 해서 저장해 둔다.

2. url이 변경될 때마다 &lt;div class="content">&lt;/div> 부분의 innerHTML 내용을 url에 맞게 1번에서 만든 컴포넌트로 바꾼다.

크게 어려울 것 같지는 않지만, 사전 지식이 하나 필요합니다.

바로 History API입니다.

#### History API
History API는 브라우저의 세션 히스토리에 접근하도록 해주는 API 입니다. 브라우저에서 사용자의 기록을 앞뒤로 탐색하고, 기록 스택을 조작할 수 있는 메서드와 프로퍼티들을 제공합니다.

즉, 탐색한 페이지에 대해 history를 쌓고, 이를 이용해 브라우저에서 url 이동, 앞으로 가기 뒤로 가기 등을 가능하게 해 줍니다.

우리가 눈 여겨볼 것은 세 가지입니다!

1. pushState

2. replaceState

3. popState

**1. pushState(state, unused, url)**

세션 히스토리에 새 url 상태를 쌓는 함수입니다.

파라미터

state : pushState()를 통해 쌓일 새 항목입니다. 자바스크립트 객체

unused : 현재 모든 브라우저에서 지원하지 않아 사용하지 않는 매개변수입니다. ""로 비워두기

url : 세션 히스토리에 새로 넣을 url 값.

**2. replaceState(state, unused, url)**

세션 히스토리에 새 url상태를 쌓지 않고, 현재의 url을 대체하는 함수입니다.

파라미터의 역할은 pushState와 동일해요.

replaceState는 뒤로 가기를 제한시켜야하는 상황에 사용하기 좋습니다.

게시글을 작성하고 pushState를 이용해 작성이 완료됐어요! 하는 페이지로 갑니다.

이 상황에서 뒤로가기를 누르면 다시 글을 작성하는 페이지로 가겠죠?

이러한 상황을 방지하기 위해 replaceState를 이용해 작성 완료 페이지로 가면 뒤로가기를 눌러도 작성 페이지로 이동할 수 없습니다.

**3. popState**

브라우저에서 페이지를 이동할 경우 발생하는 이벤트입니다.

히스토리 탐색, 뒤로 가기, 앞으로 가기, 새로고침 등의 기능이 수행되면 popState 이벤트가 발생해요.

하지만 pushState, replaceState를 실행했을 때는 popState이벤트가 발생하지 않아요.

브라우저 내장 내비게이션 요소와 연동하여 페이지 상태를 업데이트 및 관리하는 데 사용됩니다.

#### 구현 단계 1. 각 페이지의 내용을 컴포넌트화 해서 저장해 둔다.
간단한 페이지들을 만들어서 저장해 둘게요.

components/home.js

```javascript
const Home = () => {
    return `
        <div>쇼핑몰에 오신 것을 환영합니다.</div>
    `;
}

export default Home
```

components/about.js

```javascript
const About = () => {
    return `
        <div>About 페이지입니다.</div>
    `;
}

export default About
```

components/product.js

```javascript
const Products = () => {
    return `
        <div>Products</div>
        <ul>
            <li class="product-1">비니</li>
            <li class="product-2">모자</li>
            <li class="product-3">치마</li>
        </ul>
    `;
}

export default Products
```

함수형 컴포넌트들로 구현했습니다.

이제 컴포넌트들은 다 만들어졌으니, url에 맞게 이동시키는 기능을 만들면 끝이에요.

#### 구현단계 2. &lt;div class="content">&lt;/div> 부분의 HTML 내용을 url에 맞게 1번에서 만든 컴포넌트로 바꾼다
이 부분에서 구현 단계도 풀어서 써볼게요.

우선 어떤 url에 어떤 컴포넌트를 나타낼지 기록해두고 있어야겠죠?

1. routes라는 객체에 key-value로 url과 컴포넌트 저장

현재 어떤 페이지를 보여줘야 하는지 파악하고, 띄워야 합니다.

2. 현재의 url에 맞는 컴포넌트를 화면에 띄운다.

3. 버튼을 눌러 다른 페이지로 이동하면 url을 바꿔줍시다.

이렇게 세 단계면 될 것 같아요.

**1. routes라는 객체에 key-value로 url과 컴포넌트 저장**

```javascript
const app =  document.querySelector(".content");

const routes = {
    "/": Home,
    "/about" : About,
    "/products" : Products
};
```

querySelector를 통해, class 명이 content인 div 박스에 접근합니다.

그리고 routes라는 객체에 url에 맞는 컴포넌트를 등록해 둘게요.

**2. 현재의 url에 맞는 컴포넌트를 화면에 띄운다.**

```javascript
const Path = window.location.pathname;
app.innerHTML = routes[Path]();
```

Path라는 변수에 현재의 주소창에 있는 주소를 저장하고, 처음 innerHTML을 통해 조작하여 로딩되었을 때 띄우도록 합니다.

**3. 버튼을 눌러 다른 페이지로 이동하면 url을 바꿔줍시다.**

```javascript
export const changeUrl  = (requestedUrl) => {
    history.pushState(null,null,requestedUrl);
    app.innerHTML = routes[requestedUrl]();
}

window.addEventListener("click",(e)=>{
    if(e.target.classList.contains("About-button")){
        changeUrl("/about");
    }else if(e.target.classList.contains("Home-button")){
        changeUrl("/");
    }else if(e.target.classList.contains("Products-button")){
        changeUrl("/products");
    }
})
```

changeUrl이라는 함수를 만들어서, 요청받은 Url을 pushState함수를 이용하여 히스토리에 쌓아줍니다.

그리고 innerHTML로 요청받은 url에 맞는 컴포넌트를 보여줍시다.

아까 컴포넌트에서 등록해 둔 버튼의 class 명에 맞게 해당 버튼을 눌렀을 때 url을 이동하게 합니다.

그러면 changeUrl 함수에서 히스토리에 스택을 쌓고, innerHTML을 바꿔주겠죠?

**4. popState 이벤트처리**

```javascript
window.addEventListener("popstate", () => {
    changeUrl(window.location.pathname);
  });
```

popState 이벤트 감지 코드를 통해, 뒤로 가기, 앞으로 가기가 발생하였을 때 해당 Url로 잘 이동하게 해 줍니다.

하지만, 이렇게 chageUrl로 popState를 처리할 경우, 문제가 발생했습니다.

라우팅 함수인 changeUrl은 URL을 변경할 때마다 무조건 history.pushState를 사용합니다. 이로 인해 사용자가 특정 페이지에서 다른 페이지로 이동할 때마다 새로운 히스토리 엔트리가 생성됩니다.

예를 들어, Home → About → Products 순으로 이동 후, Products 페이지에서 뒤로 가기를 하면 브라우저는 URL을 About으로 변경합니다.  
popstate 이벤트가 발생하고, 핸들러가 호출되어 changeUrl("/about")를 실행합니다.

이때 changeUrl 내부에서 다시 history.pushState(null, null, "/about")가 호출되어 새로운 히스토리 엔트리가 추가됩니다.

결국 문제 상황인 뒤로가기를 눌러 Products→About→Home 이동이 되지 않는 것입니다.

그래서, popState 이벤트처리를 할 때에, chageUrl이 아닌 직접 url 이동 및 HTML 변경 방법을 사용했습니다.

```javascript
window.addEventListener("popstate", () => {
    routes[window.location.pathname]()
    app.innerHTML = routes[window.location.pathname]();
  });
```

#### 전체 코드 - URL에 따라 다른 컴포넌트가 보이는 기능
```javascript
import Home from './components/home.js'
import About from './components/about.js'
import Products from './components/products.js'
const app =  document.querySelector(".content");

const routes = {
    "/": Home,
    "/about" : About,
    "/products" : Products
};

const Path = window.location.pathname;
app.innerHTML = routes[Path]();

export const changeUrl  = (requestedUrl) => {
    history.pushState(null,null,requestedUrl);
    app.innerHTML = routes[requestedUrl]();
}

window.addEventListener("click",(e)=>{
    if(e.target.classList.contains("About-button")){
        changeUrl("/about");
    }else if(e.target.classList.contains("Home-button")){
        changeUrl("/");
    }else if(e.target.classList.contains("Products-button")){
        changeUrl("/products");
    }
})

window.addEventListener("popstate", () => {
    routes[window.location.pathname]()
    app.innerHTML = routes[window.location.pathname]();
  });
```

![최종 결과물!](img-02.gif)

*최종 결과물!*

글이 길어졌네요. 중첩 라우팅 nested routes 구현은 다음 게시글에서 진행하도록 하겠습니다.

감사합니다!
