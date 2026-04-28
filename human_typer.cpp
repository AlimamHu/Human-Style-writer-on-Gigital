#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif

#include <windows.h>
#include <gdiplus.h>
#include <iostream>
#include <string>
#include <vector>
#include <thread>
#include <random>
#include <chrono>
#include <fstream>
#include <sstream>
#include <map>
#include <cmath>
#include <algorithm>
#include "json.hpp"

using namespace Gdiplus;
using json = nlohmann::json;

#pragma comment(lib, "gdiplus.lib")
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")

// ==========================================
// 📊 GLOBAL STATE & CONFIG
// ==========================================
json MESSAGES;
json THEMES;
int SELECTED_THEME_ID = 4; // Set Theme 4 as default
bool is_typing = false;
bool stop_typing = false;
int TYPING_SPEED_MULT = 1; // 1x, 2x, 5x

// Theme properties
Color COLOR_BG(255, 28, 28, 28);
Color COLOR_TEXT(255, 255, 255, 255);
Color COLOR_BORDER(255, 68, 68, 68);
Color COLOR_COUNT(255, 0, 229, 255);

Color COLOR_READY(255, 142, 156, 147);
Color COLOR_ARMED(255, 251, 191, 36);
Color COLOR_TYPING(255, 248, 113, 113);
Color CURRENT_COLOR = COLOR_READY;

int GUI_WIDTH = 40;
int GUI_HEIGHT = 40;
float GUI_RADIUS = 20;
float GUI_ALPHA = 0.9f;
int BORDER_WIDTH = 1;

Color HexToColor(std::string hex, int alpha = 255) {
    if (hex[0] == '#') hex.erase(0, 1);
    unsigned int r, g, b;
    std::stringstream ss;
    ss << std::hex << hex.substr(0, 2); ss >> r; ss.clear();
    ss << std::hex << hex.substr(2, 2); ss >> g; ss.clear();
    ss << std::hex << hex.substr(4, 2); ss >> b;
    return Color(alpha, r, g, b);
}

// Timing
const double FATIGUE_FACTOR = 0.001;
const double MISTAKE_CHANCE = 0.015;

// ==========================================
// 📋 HISTORY & DATA PERSISTENCE
// ==========================================
json HISTORY;
std::map<uintptr_t, std::string> ID_TO_MSG;
std::map<uintptr_t, std::wstring> ID_TO_LABEL;
uintptr_t CURRENT_ID = 1000;

void SaveMessages() {
    std::ofstream f("messages.json");
    if (f.is_open()) { f << MESSAGES.dump(4); f.close(); }
}

void SaveHistory() {
    std::ofstream f("history.json");
    if (f.is_open()) { f << HISTORY.dump(4); f.close(); }
}

Color COLOR_MENU_BG(255, 48, 48, 48);
Color COLOR_MENU_HOVER(255, 60, 60, 60);

void LoadConfigs() {
    std::ifstream f_msg("messages.json");
    if (f_msg.is_open()) { f_msg >> MESSAGES; f_msg.close(); }

    std::ifstream f_hist("history.json");
    if (f_hist.is_open()) { f_hist >> HISTORY; f_hist.close(); }

    std::ifstream f_thm("themes.json");
    if (f_thm.is_open()) {
        f_thm >> THEMES;
        f_thm.close();
        
        std::string tid = std::to_string(SELECTED_THEME_ID);
        if (THEMES.contains(tid)) {
            auto& t = THEMES[tid];
            if (t.contains("width")) GUI_WIDTH = (int)t["width"] * 2; 
            if (t.contains("height")) GUI_HEIGHT = (int)t["height"] * 2;
            if (t.contains("radius")) GUI_RADIUS = (float)t["radius"] * 2;
            if (t.contains("alpha")) GUI_ALPHA = (float)t["alpha"];
            if (t.contains("bg")) COLOR_BG = HexToColor(t["bg"]);
            if (t.contains("text")) COLOR_TEXT = HexToColor(t["text"]);
            if (t.contains("border")) COLOR_BORDER = HexToColor(t["border"]);
            if (t.contains("count")) COLOR_COUNT = HexToColor(t["count"]);
            if (t.contains("menu_bg")) COLOR_MENU_BG = HexToColor(t["menu_bg"]);
            if (t.contains("menu_hover")) COLOR_MENU_HOVER = HexToColor(t["menu_hover"]);
            if (SELECTED_THEME_ID == 4) COLOR_READY = COLOR_BG;
        }
    }
}

// ==========================================
// 🎭 AI VARIATION ENGINE
// ==========================================
std::map<std::string, std::vector<std::string>> VAR_MAP = {
    {"Hey", {"Hi", "Hello", "Hey there", "Hii"}},
    {"Hi", {"Hey", "Hello", "Greetings"}},
    {"quick", {"short", "small", "fast"}},
    {"question", {"ask", "thought", "query"}},
    {"website", {"site", "page", "online presence"}},
    {"business", {"work", "company", "setup"}},
    {"customers", {"leads", "clients", "people"}},
    {"growing", {"increasing", "scaling", "boosting"}}
};

std::string AiVariate(std::string text) {
    std::stringstream ss(text);
    std::string word, result;
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_real_distribution<> dis(0, 1);

    while (ss >> word) {
        std::string clean = word;
        clean.erase(std::remove_if(clean.begin(), clean.end(), [](unsigned char c) { return ispunct(c); }), clean.end());
        
        if (VAR_MAP.count(clean) && dis(gen) < 0.4) {
            auto& variants = VAR_MAP[clean];
            std::uniform_int_distribution<> v_dis(0, (int)variants.size() - 1);
            std::string variant = variants[v_dis(gen)];
            size_t pos = word.find(clean);
            if (pos != std::string::npos) word.replace(pos, clean.length(), variant);
        }
        result += word + " ";
    }
    return result;
}

std::map<wchar_t, std::wstring> ADJACENCY_MAP = {
    {L'q', L"was"}, {L'w', L"qeasd"}, {L'e', L"wsdrf"}, {L'r', L"edftg"}, {L't', L"rfghy"},
    {L'y', L"tghju"}, {L'u', L"yhjki"}, {L'i', L"ujklo"}, {L'o', L"iklp"}, {L'p', L"ol"},
    {L'a', L"qwsz"}, {L's', L"qwedaxz"}, {L'd', L"werfsxc"}, {L'f', L"ertdgcv"}, {L'g', L"rtyfhvb"},
    {L'h', L"tyugjbn"}, {L'j', L"yuihknm"}, {L'k', L"uiojl m"}, {L'l', L"iopk"},
    {L'z', L"asx"}, {L'x', L"zsdc"}, {L'c', L"xdfv"}, {L'v', L"cfgb"}, {L'b', L"vghn"}, {L'n', L"bhjm"}, {L'm', L"njk"}
};

// ==========================================
// 📋 UTILS
// ==========================================
std::wstring s2ws(const std::string& str) {
    if (str.empty()) return L"";
    int size_needed = MultiByteToWideChar(CP_UTF8, 0, &str[0], (int)str.size(), NULL, 0);
    std::wstring wstrTo(size_needed, 0);
    MultiByteToWideChar(CP_UTF8, 0, &str[0], (int)str.size(), &wstrTo[0], size_needed);
    return wstrTo;
}

std::string ws2s(const std::wstring& wstr) {
    if (wstr.empty()) return "";
    int size_needed = WideCharToMultiByte(CP_UTF8, 0, &wstr[0], (int)wstr.size(), NULL, 0, NULL, NULL);
    std::string strTo(size_needed, 0);
    WideCharToMultiByte(CP_UTF8, 0, &wstr[0], (int)wstr.size(), &strTo[0], size_needed, NULL, NULL);
    return strTo;
}

std::wstring GetClipboardText() {
    if (!OpenClipboard(NULL)) return L"";
    HANDLE hData = GetClipboardData(CF_UNICODETEXT);
    if (hData == NULL) {
        CloseClipboard();
        return L"";
    }
    wchar_t* pszText = static_cast<wchar_t*>(GlobalLock(hData));
    if (pszText == NULL) {
        CloseClipboard();
        return L"";
    }
    std::wstring text(pszText);
    GlobalUnlock(hData);
    CloseClipboard();
    return text;
}

void AddToHistory(std::string text) {
    if (text.empty()) return;
    auto it = std::find(HISTORY.begin(), HISTORY.end(), text);
    if (it != HISTORY.end()) HISTORY.erase(it);
    HISTORY.insert(HISTORY.begin(), text);
    if (HISTORY.size() > 40) HISTORY.erase(HISTORY.end() - 1);
    SaveHistory();
}

// ==========================================
// ⚙️ TYPING ENGINE
// ==========================================
void SendKey(wchar_t ch) {
    INPUT input = {0};
    input.type = INPUT_KEYBOARD;
    input.ki.wScan = ch;
    input.ki.dwFlags = KEYEVENTF_UNICODE;
    SendInput(1, &input, sizeof(INPUT));

    input.ki.dwFlags |= KEYEVENTF_KEYUP;
    SendInput(1, &input, sizeof(INPUT));
}

void SendBackspace() {
    INPUT input = {0};
    input.type = INPUT_KEYBOARD;
    input.ki.wVk = VK_BACK;
    SendInput(1, &input, sizeof(INPUT));
    input.ki.dwFlags = KEYEVENTF_KEYUP;
    SendInput(1, &input, sizeof(INPUT));
}

void HumanType(std::wstring text) {
    is_typing = true;
    stop_typing = false;
    CURRENT_COLOR = COLOR_ARMED;
    
    // Wait for current click to be released
    while (GetAsyncKeyState(VK_LBUTTON) & 0x8000) {
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }

    while (!(GetAsyncKeyState(VK_LBUTTON) & 0x8000)) {
        if (stop_typing) { is_typing = false; CURRENT_COLOR = COLOR_READY; return; }
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }
    
    std::this_thread::sleep_for(std::chrono::milliseconds(300));
    CURRENT_COLOR = COLOR_TYPING;

    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_real_distribution<> dis(0, 1);
    std::uniform_real_distribution<> delay_dis(0.02, 0.05);

    int typed_count = 0;
    bool in_burst = false;
    int burst_remaining = 0;

    std::this_thread::sleep_for(std::chrono::milliseconds(500 + (int)(dis(gen) * 1000)));

    for (wchar_t ch : text) {
        if (stop_typing) break;

        if (dis(gen) < MISTAKE_CHANCE && iswalnum(ch) && ch < 128) {
            wchar_t lch = towlower(ch);
            if (ADJACENCY_MAP.count(lch)) {
                std::wstring adj = ADJACENCY_MAP[lch];
                std::uniform_int_distribution<> adj_dis(0, (int)adj.length() - 1);
                SendKey(adj[adj_dis(gen)]);
                std::this_thread::sleep_for(std::chrono::milliseconds(100 + (int)(dis(gen) * 150)));
                SendBackspace();
                std::this_thread::sleep_for(std::chrono::milliseconds(50 + (int)(dis(gen) * 100)));
            }
        }

        SendKey(ch);
        typed_count++;

        if (!in_burst && dis(gen) < 0.3) {
            in_burst = true;
            burst_remaining = 3 + (int)(dis(gen) * 5);
        }

        double delay;
        if (in_burst) {
            delay = 0.01 + (dis(gen) * 0.02);
            burst_remaining--;
            if (burst_remaining <= 0) in_burst = false;
        } else {
            delay = delay_dis(gen);
        }

        delay += (typed_count * FATIGUE_FACTOR);

        if (ch == L'.' || ch == L',' || ch == L'!' || ch == L'?') delay += 0.3 + (dis(gen) * 0.4);
        else if (ch == L' ') delay += 0.05 + (dis(gen) * 0.07);
        else if (ch == L'\n') delay += 0.5 + (dis(gen) * 0.7);
        
        std::this_thread::sleep_for(std::chrono::milliseconds((int)(delay * 1000 / TYPING_SPEED_MULT)));
    }

    is_typing = false;
    CURRENT_COLOR = COLOR_READY;
}

// ==========================================
// 🎨 UI & WINDOW
// ==========================================
HWND hMainWnd = NULL;

void DrawUI(HDC hdc, int width, int height) {
    Graphics g(hdc);
    g.SetSmoothingMode(SmoothingModeAntiAlias);
    g.Clear(Color(0, 0, 0, 0)); 

    GraphicsPath path;
    path.AddArc((REAL)5, (REAL)5, (REAL)GUI_RADIUS, (REAL)GUI_RADIUS, (REAL)180, (REAL)90);
    path.AddArc((REAL)(width - 5 - GUI_RADIUS), (REAL)5, (REAL)GUI_RADIUS, (REAL)GUI_RADIUS, (REAL)270, (REAL)90);
    path.AddArc((REAL)(width - 5 - GUI_RADIUS), (REAL)(height - 5 - GUI_RADIUS), (REAL)GUI_RADIUS, (REAL)GUI_RADIUS, (REAL)0, (REAL)90);
    path.AddArc((REAL)5, (REAL)(height - 5 - GUI_RADIUS), (REAL)GUI_RADIUS, (REAL)GUI_RADIUS, (REAL)90, (REAL)90);
    path.CloseFigure();

    SolidBrush brush(CURRENT_COLOR);
    g.FillPath(&brush, &path);
    Pen pen(COLOR_BORDER, (float)BORDER_WIDTH);
    g.DrawPath(&pen, &path);
}

void UpdateLayered(HWND hwnd) {
    RECT rect;
    GetWindowRect(hwnd, &rect);
    int w = rect.right - rect.left;
    int h = rect.bottom - rect.top;

    HDC hdcScreen = GetDC(NULL);
    HDC hdcMem = CreateCompatibleDC(hdcScreen);
    HBITMAP hbmMem = CreateCompatibleBitmap(hdcScreen, w, h);
    SelectObject(hdcMem, hbmMem);

    DrawUI(hdcMem, w, h);

    POINT ptSrc = {0, 0};
    SIZE sizeWnd = {w, h};
    BLENDFUNCTION blend = {AC_SRC_OVER, 0, 255, AC_SRC_ALPHA};
    POINT ptDest = {rect.left, rect.top};

    UpdateLayeredWindow(hwnd, hdcScreen, &ptDest, &sizeWnd, hdcMem, &ptSrc, 0, &blend, ULW_ALPHA);

    DeleteObject(hbmMem);
    DeleteDC(hdcMem);
    ReleaseDC(NULL, hdcScreen);
}

void BuildMenuRecursive(HMENU hMenu, json& data) {
    for (auto& [key, val] : data.items()) {
        if (key == "count") continue;
        
        std::wstring wkey = s2ws(key);
        if (val.is_object()) {
            if (val.contains("en")) {
                HMENU hSub = CreatePopupMenu();
                
                AppendMenu(hSub, MF_OWNERDRAW, CURRENT_ID, (LPCWSTR)CURRENT_ID); 
                ID_TO_LABEL[CURRENT_ID] = L"English"; ID_TO_MSG[CURRENT_ID++] = val["en"];
                
                if (val.contains("hi_en")) {
                    AppendMenu(hSub, MF_OWNERDRAW, CURRENT_ID, (LPCWSTR)CURRENT_ID);
                    ID_TO_LABEL[CURRENT_ID] = L"Hinglish"; ID_TO_MSG[CURRENT_ID++] = val["hi_en"];
                }
                if (val.contains("hi")) {
                    AppendMenu(hSub, MF_OWNERDRAW, CURRENT_ID, (LPCWSTR)CURRENT_ID);
                    ID_TO_LABEL[CURRENT_ID] = L"Hindi"; ID_TO_MSG[CURRENT_ID++] = val["hi"];
                }
                
                AppendMenu(hMenu, MF_OWNERDRAW | MF_POPUP, (UINT_PTR)hSub, (LPCWSTR)(UINT_PTR)hSub);
                ID_TO_LABEL[(uintptr_t)hSub] = wkey;
            } else {
                HMENU hSub = CreatePopupMenu();
                BuildMenuRecursive(hSub, val);
                AppendMenu(hMenu, MF_OWNERDRAW | MF_POPUP, (UINT_PTR)hSub, (LPCWSTR)(UINT_PTR)hSub);
                ID_TO_LABEL[(uintptr_t)hSub] = wkey;
            }
        } else if (val.is_string()) {
            AppendMenu(hMenu, MF_OWNERDRAW, CURRENT_ID, (LPCWSTR)CURRENT_ID);
            ID_TO_LABEL[CURRENT_ID] = wkey;
            ID_TO_MSG[CURRENT_ID++] = val.get<std::string>();
        }
    }
}

void ShowMessageMenu(HWND hwnd) {
    HMENU hMenu = CreatePopupMenu();
    ID_TO_MSG.clear();
    ID_TO_LABEL.clear();
    CURRENT_ID = 1000;

    const int ID_POWER_OFF = 10;
    const int ID_SPEED_TOGGLE = 11;
    const int ID_LIVE_RESET = 12;
    const int ID_DATETIME = 13;

    // Use SetMenuInfo to make the menu window background dark
    MENUINFO mi = { sizeof(mi) };
    mi.fMask = MIM_BACKGROUND | MIM_APPLYTOSUBMENUS;
    mi.hbrBack = CreateSolidBrush(RGB(48, 48, 48));
    SetMenuInfo(hMenu, &mi);

    // --- TOP PART ---
    // 1. RECENT
    if (!HISTORY.empty()) {
        HMENU hRecent = CreatePopupMenu();
        SetMenuInfo(hRecent, &mi);
        for (auto& item : HISTORY) {
            std::string s = item.get<std::string>();
            std::wstring ws = s2ws(s.length() > 30 ? s.substr(0, 27) + "..." : s);
            AppendMenu(hRecent, MF_OWNERDRAW, CURRENT_ID, (LPCWSTR)CURRENT_ID);
            ID_TO_LABEL[CURRENT_ID] = ws;
            ID_TO_MSG[CURRENT_ID++] = s;
        }
        AppendMenu(hMenu, MF_OWNERDRAW | MF_POPUP, (UINT_PTR)hRecent, (LPCWSTR)(UINT_PTR)hRecent);
        ID_TO_LABEL[(uintptr_t)hRecent] = L"🕒 RECENT";
    }

    // 2. CUSTOM VAULTS
    if (MESSAGES.contains("outreach") && MESSAGES["outreach"].contains("message")) {
        HMENU hVault = CreatePopupMenu();
        SetMenuInfo(hVault, &mi);
        BuildMenuRecursive(hVault, MESSAGES["outreach"]["message"]);
        AppendMenu(hMenu, MF_OWNERDRAW | MF_POPUP, (UINT_PTR)hVault, (LPCWSTR)(UINT_PTR)hVault);
        ID_TO_LABEL[(uintptr_t)hVault] = L"⚡ CUSTOM VAULTS";
    }

    // 3. LIVE RESET
    AppendMenu(hMenu, MF_OWNERDRAW, ID_LIVE_RESET, (LPCWSTR)ID_LIVE_RESET);
    ID_TO_LABEL[ID_LIVE_RESET] = L"🔄 LIVE RESET";

    AppendMenu(hMenu, MF_OWNERDRAW, 0, (LPCWSTR)0);
    ID_TO_LABEL[0] = L"---";

    // --- MIDDLE PART ---
    if (MESSAGES.contains("outreach")) {
        json outreach_no_msg = MESSAGES["outreach"];
        outreach_no_msg.erase("message");
        BuildMenuRecursive(hMenu, outreach_no_msg);
    }
    if (MESSAGES.contains("phrases")) {
        BuildMenuRecursive(hMenu, MESSAGES["phrases"]);
    }

    AppendMenu(hMenu, MF_OWNERDRAW, 0, (LPCWSTR)0);
    ID_TO_LABEL[0] = L"---";

    // --- BOTTOM PART ---
    // Power Off
    AppendMenu(hMenu, MF_OWNERDRAW, ID_POWER_OFF, (LPCWSTR)ID_POWER_OFF);
    ID_TO_LABEL[ID_POWER_OFF] = L"🔴 Power Off";

    // Speed Toggle
    std::wstring speed_label = L"⚡ Speed: " + std::to_wstring(TYPING_SPEED_MULT) + L"x";
    AppendMenu(hMenu, MF_OWNERDRAW, ID_SPEED_TOGGLE, (LPCWSTR)ID_SPEED_TOGGLE);
    ID_TO_LABEL[ID_SPEED_TOGGLE] = speed_label;

    // Date & Time (Icons)
    AppendMenu(hMenu, MF_OWNERDRAW, ID_DATETIME, (LPCWSTR)ID_DATETIME);
    ID_TO_LABEL[ID_DATETIME] = L"🕒📅";
    ID_TO_MSG[ID_DATETIME] = "__DATETIME__";

    RECT rect;
    GetWindowRect(hwnd, &rect);
    SetForegroundWindow(hwnd);
    int x = (rect.left + rect.right) / 2;
    int y = rect.top - 2; 

    int sel = TrackPopupMenu(hMenu, TPM_RETURNCMD | TPM_BOTTOMALIGN | TPM_CENTERALIGN, x, y, 0, hwnd, NULL);
    
    DeleteObject(mi.hbrBack);
    
    if (sel == ID_POWER_OFF) {
        PostQuitMessage(0);
    } else if (sel == ID_SPEED_TOGGLE) {
        if (TYPING_SPEED_MULT == 1) TYPING_SPEED_MULT = 2;
        else if (TYPING_SPEED_MULT == 2) TYPING_SPEED_MULT = 5;
        else TYPING_SPEED_MULT = 1;
    } else if (sel == ID_LIVE_RESET) {
        LoadConfigs();
    } else if (sel == ID_DATETIME || (sel >= 1000 && ID_TO_MSG.count(sel))) {
        std::string text = "";
        if (sel == ID_DATETIME) text = "__DATETIME__";
        else text = ID_TO_MSG[sel];

        if (text == "__DATETIME__") {
            auto now = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
            char buf[100];
            struct tm ltm;
            localtime_s(&ltm, &now);
            strftime(buf, sizeof(buf), "%B %d, %Y %I:%M %p", &ltm);
            text = buf;
        } else {
            static std::default_random_engine e(static_cast<unsigned>(time(0)));
            std::uniform_real_distribution<> d(0, 1);
            if (d(e) < 0.5) text = AiVariate(text);
        }

        AddToHistory(text);
        std::thread(HumanType, s2ws(text)).detach();
    }
    DestroyMenu(hMenu);
}

LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
        case WM_CREATE:
            SetTimer(hwnd, 1, 100, NULL);
            AddClipboardFormatListener(hwnd);
            return 0;
        case WM_CLIPBOARDUPDATE: {
            std::wstring clip = GetClipboardText();
            if (!clip.empty()) {
                AddToHistory(ws2s(clip));
            }
            return 0;
        }
        case WM_TIMER:
            UpdateLayered(hwnd);
            return 0;
        case WM_MEASUREITEM: {
            MEASUREITEMSTRUCT* mis = (MEASUREITEMSTRUCT*)lParam;
            if (mis->CtlType == ODT_MENU) {
                mis->itemWidth = 160;
                mis->itemHeight = 22;
                return TRUE;
            }
            return FALSE;
        }
        case WM_DRAWITEM: {
            DRAWITEMSTRUCT* dis = (DRAWITEMSTRUCT*)lParam;
            if (dis->CtlType == ODT_MENU) {
                Graphics g(dis->hDC);
                
                uintptr_t item_id = (uintptr_t)dis->itemData;
                if (item_id == 0) item_id = dis->itemID;

                std::wstring label = L"Unknown";
                if (ID_TO_LABEL.count(item_id)) label = ID_TO_LABEL[item_id];
                else if (ID_TO_LABEL.count(dis->itemID)) label = ID_TO_LABEL[dis->itemID];
                else if (ID_TO_LABEL.count(dis->itemData)) label = ID_TO_LABEL[dis->itemData];
                
                // Draw Background
                Color bg = (dis->itemState & ODS_SELECTED) ? COLOR_MENU_HOVER : COLOR_MENU_BG;
                SolidBrush br(bg);
                g.FillRectangle(&br, (INT)dis->rcItem.left, (INT)dis->rcItem.top, (INT)(dis->rcItem.right - dis->rcItem.left), (INT)(dis->rcItem.bottom - dis->rcItem.top));
                
                if (label == L"---") {
                    Pen p(COLOR_BORDER, 1);
                    g.DrawLine(&p, (INT)(dis->rcItem.left + 5), (INT)(dis->rcItem.top + (dis->rcItem.bottom - dis->rcItem.top) / 2), (INT)(dis->rcItem.right - 5), (INT)(dis->rcItem.top + (dis->rcItem.bottom - dis->rcItem.top) / 2));
                } else {
                    // Use Win32 DrawTextW for reliable rendering
                    SetBkMode(dis->hDC, TRANSPARENT);
                    SetTextColor(dis->hDC, (dis->itemState & ODS_SELECTED) ? RGB(48,48,48) : RGB(255,255,255));
                    
                    HFONT hFont = CreateFontW(-12, 0, 0, 0, FW_NORMAL, FALSE, FALSE, FALSE, DEFAULT_CHARSET, OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH | FF_DONTCARE, L"Segoe UI");
                    HFONT hOldFont = (HFONT)SelectObject(dis->hDC, hFont);
                    
                    RECT textRect = dis->rcItem;
                    textRect.left += 12;
                    textRect.right -= 20;
                    DrawTextW(dis->hDC, label.c_str(), -1, &textRect, DT_SINGLELINE | DT_VCENTER | DT_LEFT);
                    
                    // Submenu Arrow
                    if (item_id < 1000 && item_id != 0) {
                        RECT arrowRect = dis->rcItem;
                        arrowRect.right -= 10;
                        DrawTextW(dis->hDC, L"›", -1, &arrowRect, DT_SINGLELINE | DT_VCENTER | DT_RIGHT);
                    }
                    
                    SelectObject(dis->hDC, hOldFont);
                    DeleteObject(hFont);
                }
                return TRUE;
            }
            return FALSE;
        }
        case WM_MOUSEMOVE: {
            TRACKMOUSEEVENT tme;
            tme.cbSize = sizeof(TRACKMOUSEEVENT);
            tme.dwFlags = TME_HOVER;
            tme.hwndTrack = hwnd;
            tme.dwHoverTime = 200; 
            TrackMouseEvent(&tme);
            return 0;
        }
        case WM_MOUSEHOVER: {
            if (!is_typing) {
                ShowMessageMenu(hwnd);
            }
            return 0;
        }
        case WM_LBUTTONDOWN:
            if (!is_typing) {
                std::wstring clip = GetClipboardText();
                if (!clip.empty()) {
                    std::string text = ws2s(clip);
                    static std::default_random_engine e(static_cast<unsigned>(time(0)));
                    std::uniform_real_distribution<> d(0, 1);
                    if (d(e) < 0.5) text = AiVariate(text);
                    
                    AddToHistory(text);
                    std::thread(HumanType, s2ws(text)).detach();
                }
            }
            return 0;
        case WM_RBUTTONDOWN:
            ShowMessageMenu(hwnd);
            return 0;
        case WM_HOTKEY:
            if (wParam == 1) { // CTRL+ALT+H
                ShowMessageMenu(hwnd);
            } else if (wParam == 2) { // ESC
                stop_typing = true;
            }
            return 0;
        case WM_DESTROY:
            RemoveClipboardFormatListener(hwnd);
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProc(hwnd, msg, wParam, lParam);
}

int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    // Init GDI+
    GdiplusStartupInput gdiplusStartupInput;
    ULONG_PTR gdiplusToken;
    GdiplusStartup(&gdiplusToken, &gdiplusStartupInput, NULL);

    // Load Data
    LoadConfigs();

    // Register Hotkeys
    RegisterHotKey(NULL, 1, MOD_CONTROL | MOD_ALT, 'H');
    RegisterHotKey(NULL, 2, 0, VK_ESCAPE);

    // Create Window
    WNDCLASS wc = {0};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = L"HumanTyperClass";
    RegisterClass(&wc);

    int w = GUI_WIDTH + 10, h = GUI_HEIGHT + 10;
    int x = (GetSystemMetrics(SM_CXSCREEN) - w) / 2;
    int y = GetSystemMetrics(SM_CYSCREEN) - h - 50;

    hMainWnd = CreateWindowEx(WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW,
                               L"HumanTyperClass", L"Typer",
                               WS_POPUP, x, y, w, h, NULL, NULL, hInstance, NULL);

    ShowWindow(hMainWnd, nCmdShow);

    MSG msg;
    while (GetMessage(&msg, NULL, 0, 0)) {
        TranslateMessage(&msg);
        DispatchMessage(&msg);
    }

    GdiplusShutdown(gdiplusToken);
    return 0;
}
