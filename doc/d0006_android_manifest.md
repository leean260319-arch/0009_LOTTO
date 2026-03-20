# d0006_android_manifest.md - AndroidManifest 설계

> 양식 (Template Only)

---

## 문서 이력 관리

| 버전 | 날짜 | 변경 내용 | 작성자 |
|------|------|----------|--------|
| v01 | 2026-02-24 | 초기 작성 | 엔티티 |

---

## 1. 매니페스트 개요

### 1.1 기본 정보

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools"
    package="[패키지명]">
    
    <!-- 최소 SDK: Android 8.0 (API 26) -->
    <!-- 목표 SDK: Android 14 (API 34) -->
```

---

## 2. 권한 목록

### 2.1 필수 권한 (Must Have)

| 권한 | 설명 | 사용 시점 |
|------|------|----------|
| [권한] | [설명] | [시점] |

### 2.2 선택 권한 (Should Have)

| 권한 | 설명 | 사용 시점 |
|------|------|----------|
| [권한] | [설명] | [시점] |

---

## 3. 서비스 선언

### 3.1 접근성 서비스

```xml
<service
    android:name="[서비스명]"
    android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE"
    ... >
```

### 3.2 접근성 서비스 설정

```xml
<accessibility-service ... />
```

### 3.3 플로팅 오버레이 서비스

```xml
<service ... />
```

---

## 4. 액티비티 선언

### 4.1 메인 액티비티

```xml
<activity ... />
```

### 4.2 설정 액티비티

```xml
<activity ... />
```

---

## 5. 리시버 선언

### 5.1 부팅 완료 리시버

```xml
<receiver ... />
```

---

## 6. 메타데이터

### 6.1 AdMob 앱 ID

```xml
<meta-data ... />
```

---

## 7. 속성 및 쿼리

### 7.1 쿼리할 패키지

```xml
<queries>
    ...
</queries>
```

---

## 8. 전체 매니페스트 예시

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest ...>
    <!-- 권한 -->
    <!-- 애플리케이션 -->
    <!-- 서비스 -->
    <!-- 액티비티 -->
    <!-- 리시버 -->
</manifest>
```

---

## 9. 플레이스토어 정책 대응

### 9.1 접근성 서비스 선언

| 항목 | 값 | 설명 |
|------|-----|------|
| [항목] | [값] | [설명] |

---

## 문서 종료
