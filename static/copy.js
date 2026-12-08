// 모든 코드 블록 오른쪽 위에 복사 버튼 달기
document.querySelectorAll("pre").forEach(function (pre) {
  var button = document.createElement("button");
  button.className = "copy-button";
  button.type = "button";
  button.textContent = "복사";

  button.addEventListener("click", function () {
    var code = pre.querySelector("code") || pre;
    navigator.clipboard.writeText(code.innerText).then(
      function () { button.textContent = "복사됨!"; },
      function () { button.textContent = "실패"; }
    );
    setTimeout(function () { button.textContent = "복사"; }, 1500);
  });

  pre.appendChild(button);
});
