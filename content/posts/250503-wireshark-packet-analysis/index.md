+++
title = 'WireShark로 네트워크 패킷 분석하기'
slug = 'wireshark-packet-analysis'
date = 2025-05-03T01:20:28+09:00
category = 'CS Series'
draft = false
+++

인터넷 통신이 어떻게 발생하고 있는지 패킷을 직접 추적하여 확인해보고 싶었다.

그래서 프로토콜마다 패킷 전송 과정을 캡처해보기로 했다. 그리고 각 프로토콜의 헤더도 확인해보자!

## 프로젝트 목표
- Ubuntu 서버에서 Wireshark를 이용해 네트워크 트래픽을 직접 캡처하기
- TCP, UDP, ICMP 프로토콜마다 패킷을 확인하고 분석하기

### 환경 세팅

#### 준비물

- VMware Workstation에 설치된 **Ubuntu Server**
- Windows Host PC
- Wireshark 설치 (Windows용)
- WinSCP 설치 (파일 전송용)

#### 설치한 도구

tshark를 설치해주도록 한다.

```bash
sudo apt update
sudo apt install wireshark tshark open-vm-tools open-vm-tools-desktop
```

**삽질 포인트**

설치 중 "non-superuser가 패킷을 캡처할 수 있게 허용할까요?" → NO를 선택할 경우, 수동으로 wireshark 그룹과 권한을 설정해야한다.

```bash
sudo groupadd wireshark
sudo usermod -aG wireshark $(whoami)
sudo chgrp wireshark /usr/bin/dumpcap
sudo chmod 750 /usr/bin/dumpcap
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/dumpcap
newgrp wireshark
```

## 인터페이스 목록 확인하기
```bash
tshark -D
```

![인터페이스 목록](img-01.png)

*인터페이스 목록*

→ 1. ens33 인터페이스 사용한다는 것을 알 수 있다.

#### ens33은 무엇인가?

ens33는 **리눅스(Ubuntu, CentOS 등)** 시스템에서 **네트워크 인터페이스 이름**

- en: **Ethernet** 인터페이스 (유선 LAN 카드라는 뜻)
- s33: **Slot 33**에 장착된 장치 (PCI 슬롯 번호 기반으로 이름이 붙음)

즉,  "PCI 슬롯 33번에 연결된 Ethernet 카드”

Predictable Network Interface Names" (예측 가능한 네트워크 인터페이스 이름) 정책을 적용해서, 슬롯/장치위치 기반으로 고정된 이름을 주는 것.

부팅할 때마다 이름이 바뀌지 않고 항상 ens33은 ens33이다.

**패킷 캡처 시작**

```bash
sudo tshark -i 1
```

## 트래픽 발생시키기
Host(Windows)에서 ping google.com을 하여 ICMP 패킷을 발생시키기로 했다.

※ 이상하게도 ping으로 인한 ICMP 패킷이 감지되지 않았다.

![구글에 핑 보내기~](img-02.png)

*구글에 핑 보내기~*

### NAT 모드에서 ens33에 외부 트래픽이 캡처되지 않는 이유와 해결 방법

Wireshark를 이용해 VM(Ubuntu)에서 ens33 인터페이스를 캡처하는 중,

Host(Windows) PC에서 ping [google.com](http://google.com) 을 했지만,

**ens33 인터페이스에서는 해당 ICMP 패킷이 보이지 않는 현상**이 발생했다.

이 문제는 **VM의 네트워크 연결 모드가 NAT(Network Address Translation)** 로 설정되어 있기 때문에 발생했다.

**NAT 모드란?**

- VMware NAT 모드는 VM이 직접 외부 네트워크(인터넷)와 통신하는 것이 아니라,
- **Host(Windows)** 가 **프록시(게이트웨이)** 역할을 해서 대신 인터넷에 요청을 보내고, 응답을 받아 VM에 전달하는 방식이다.

즉, **VM → Host → 인터넷** 이런 경로로 트래픽이 나가게 된다.

이 구조에서는:

- VM이 ens33 인터페이스를 통해 **Host로만 트래픽을 보내고**
- **Host가 외부([google.com](http://google.com))** 로 별도로 트래픽을 내보내기 때문에,
- ens33에서는 **Host와 VM 사이의 내부 통신**만 보이고,
- **Host ↔ 인터넷 사이의 외부 통신**은 ens33을 직접 지나가지 않는다.

결론은 ,

ens33에서는 VM 내부 패킷(Host로 가는 것)까지만 캡처되고,

Host가 보내는 외부 ping 트래픽은 캡처되지 않는다.

### 해결 방법

#### 1. VM 내부에서 직접 ping 실행

VM 자체에서 인터넷 대상으로 직접 트래픽을 발생시키면,

ens33 인터페이스를 통해 나가게 되어 정상적으로 패킷이 캡처된다.

#### 2. Windows → VM 자체 IP로 ping

Host에서 VM의 IP주소로 직접 ping을 보내면,

Host → VM 트래픽이 ens33을 통과하게 되어 캡처가 가능하다.

#### 3. 네트워크 모드를 Bridged로 변경

가장 근본적인 해결 방법은 **VM의 네트워크 모드를 NAT에서 Bridged로 변경하는 것**이다.

**Bridged 모드란?**

- VM이 Host와 같은 물리적 네트워크(LAN)에 직접 연결된다.
- VM이 독립된 네트워크 장비처럼 동작하면서 자체적으로 인터넷 통신을 하게 된다.

이 경우:

- VM이 직접 외부 서버([google.com](http://google.com))로 트래픽을 내보내기 때문에,
- ens33 인터페이스를 통해 외부로 나가는 ping 트래픽이 바로 캡처된다.

**설정 방법:**

1. VMware Workstation에서 VM 전원 Off
2. VM Settings → Network Adapter → Bridged 선택
3. VM 재부팅 후 IP 주소 확인 (Host와 같은 네트워크 대역)

## 캡처 파일 저장 및 Wireshark 분석
캡처 파일 저장하기

```bash
sudo tshark -i 1 -w /tmp/first_capture.pcapng
```

**삽질 포인트**

경로에 /tmp/를 앞에 붙이지 않을 경우, root에 대한 권한이 없어 permission denied가 나타날 수 있다.

파일 복사 전 소유자 변경:

```bash
sudo chown 사용자명:사용자명 /tmp/first_capture.pcapng
```

WinSCP를 이용해 파일을 Windows로 전송.

### Windows에서 Wireshark로 열기

1. Wireshark 실행
2. File → Open → first\_capture.pcapng 파일 열기
3. icmp 필터 적용 후 ICMP 패킷 선택 분석

ICMP 프로토콜을 예시로 먼저 들었는데, 다른 프로토콜 (TCP/UDP 등..) 모두 이런 방식으로 패킷 캡처가 가능하다.

## 패킷 분석 결과
#### ICMP
![캡처된 패킷을 wireshark에서 확인한 이미지](img-03.png)

*캡처된 패킷을 wireshark에서 확인한 이미지*

여기서, 우리는 ICMP만 보고자 했으므로, 이를 필터를 적용하여 ICMP만 확인하자.

![상단 필터 입력란에 ICMP를 입력하여 ICMP 패킷만 확인 가능했다.](img-04.png)

*상단 필터 입력란에 ICMP를 입력하여 ICMP 패킷만 확인 가능했다.*

![ICMP 패킷 헤더도 확인할 수 있었다.](img-05.png)

*ICMP 패킷 헤더도 확인할 수 있었다.*

#### TCP
<http://example.com> 으로 curl 요청을 보내 tcp 패킷을 발생시켰다.

```bash
curl http://example.com
```

tshark로 tcp 80포트 캡처하기

```bash
sudo tshark -i ens33 -f "tcp port 80"
```

![](img-06.png)

port 80으로 전송하고,전달 받은 패킷들을 확인할 수 있었다.

TCP 3-way handshake (SYN, SYN\_ACK, ACK) 과

TCP 종료 (FIN\_ACK,ACK) 을 확인할 수 있었다.

### UDP
host에서 dig [google.com](http://google.com) 을 이용해 DNS 요청을 하여 UDP를 발생시켰다.

```bash
dig google.com
```

tshark로 udp 패킷 캡처하는 명령어

```bash
sudo tshark -i ens33 -f "udp"
```

![서버에서 dig한 결과](img-07.png)

*서버에서 dig한 결과*

![wireshark에서 필터링을 통해 udp 패킷 확인](img-08.png)

*wireshark에서 필터링을 통해 udp 패킷 확인*

![하단에서 UDP 헤더와 DNS 요청이 발생했음을 확인할 수 있었다.](img-09.png)

*하단에서 UDP 헤더와 DNS 요청이 발생했음을 확인할 수 있었다.*
