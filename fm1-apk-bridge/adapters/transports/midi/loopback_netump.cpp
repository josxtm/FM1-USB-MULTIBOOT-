// FAB-DJ-003. Test-only linker guards restrict exact upstream UDP to loopback.
// Real sockets and real NetUMP endpoints; no implementation of the wire protocol.
#include "NetUMP.h"
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include <array>
#include <cerrno>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <thread>
#include <vector>

namespace {
using WordPair = std::array<uint32_t, 2>;
using Fixture = std::array<WordPair, 5>;
unsigned short port_a, port_b;
unsigned bind_count = 0, send_count = 0, recv_count = 0, denied = 0;
constexpr Fixture a_to_b{{
    {0x40903c00, 0x80000000}, {0x40b04a00, 0x3456789a}, {0x40803c00, 0x30000000},
    {0x30037d01, 0x02000000}, {0x10f80000, 0}
}};
constexpr Fixture b_to_a{{
    {0x41914100, 0x65000000}, {0x41b10700, 0xfedcba98}, {0x41814100, 0x20000000},
    {0x31037d03, 0x04000000}, {0x11f80000, 0}
}};
constexpr std::array<const char*, 5> types{{"note_on", "cc", "note_off", "sysex7", "clock"}};

bool valid(const sockaddr_in& a) {
    return a.sin_family == AF_INET && a.sin_addr.s_addr == htonl(INADDR_LOOPBACK)
        && (ntohs(a.sin_port) == port_a || ntohs(a.sin_port) == port_b);
}
bool valid_local(int fd, const sockaddr_in& peer) {
    sockaddr_in local{};
    socklen_t len = sizeof local;
    return getsockname(fd, reinterpret_cast<sockaddr*>(&local), &len) == 0
        && len == sizeof local && valid(local) && local.sin_port != peer.sin_port;
}
int deny() { ++denied; errno = EACCES; return -1; }
void need(bool pass, const char* message) {
    if (!pass) throw std::runtime_error(message);
}
unsigned short reserve_port(int& fd) {
    fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    need(fd >= 0, "UDP socket unavailable");
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    extern int raw_bind(int, const sockaddr*, socklen_t);
    need(raw_bind(fd, reinterpret_cast<const sockaddr*>(&a), sizeof a) == 0, "loopback reservation");
    socklen_t len = sizeof a;
    need(getsockname(fd, reinterpret_cast<sockaddr*>(&a), &len) == 0, "loopback port lookup");
    return ntohs(a.sin_port);
}
struct Inbox {
    std::vector<WordPair> messages;
};
void receive(void* context, uint32_t* words) {
    auto& inbox = *static_cast<Inbox*>(context);
    if (inbox.messages.size() >= 20) throw std::runtime_error("unexpected MIDI count");
    uint32_t mt = words[0] >> 28;
    need(mt == 1 || mt == 3 || mt == 4, "unexpected message type");
    inbox.messages.push_back({words[0], mt == 1 ? 0u : words[1]});
}
template <typename Check>
void pump(CNetUMPHandler& a, CNetUMPHandler& b, Check check, const char* message) {
    for (unsigned i = 0; i < 2500; ++i) {
        a.RunSession();
        b.RunSession();
        if (check()) return;
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    throw std::runtime_error(message);
}
void compare(const char* label, const Inbox& inbox, const Fixture& expected) {
    need(inbox.messages.size() == expected.size(), "wrong UMP count");
    for (size_t i = 0; i < expected.size(); ++i) {
        auto word = inbox.messages[i];
        need(word == expected[i], "UMP mismatch or ordering");
        if (i == 4)
            std::printf("%s %s %08x\n", label, types[i], word[0]);
        else
            std::printf("%s %s %08x %08x\n", label, types[i], word[0], word[1]);
    }
}
} // namespace

extern "C" int __real_bind(int, const sockaddr*, socklen_t);
namespace {
int raw_bind(int fd, const sockaddr* addr, socklen_t len) { return __real_bind(fd, addr, len); }
}

extern "C" int __wrap_bind(int fd, const sockaddr* addr, socklen_t len) {
    if (addr == nullptr || len != sizeof(sockaddr_in)) return deny();
    sockaddr_in local{};
    std::memcpy(&local, addr, sizeof local);
    if (local.sin_addr.s_addr == htonl(INADDR_ANY)) local.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (!valid(local)) return deny();
    int result = raw_bind(fd, reinterpret_cast<const sockaddr*>(&local), len);
    if (result == 0) ++bind_count;
    return result;
}
extern "C" ssize_t __real_sendto(int, const void*, size_t, int, const sockaddr*, socklen_t);
extern "C" ssize_t __wrap_sendto(int fd, const void* data, size_t size, int flags,
                                const sockaddr* addr, socklen_t len) {
    sockaddr_in peer{};
    if (addr == nullptr || len != sizeof peer) return deny();
    std::memcpy(&peer, addr, sizeof peer);
    if (!valid(peer) || !valid_local(fd, peer)) return deny();
    const auto sent = __real_sendto(fd, data, size, flags, addr, len);
    if (sent > 0) ++send_count;
    return sent;
}
extern "C" ssize_t __real_recvfrom(int, void*, size_t, int, sockaddr*, socklen_t*);
extern "C" ssize_t __wrap_recvfrom(int fd, void* data, size_t size, int flags,
                                  sockaddr* addr, socklen_t* len) {
    const auto count = __real_recvfrom(fd, data, size, flags | MSG_DONTWAIT, addr, len);
    if (count < 0) return count;
    sockaddr_in peer{};
    if (addr == nullptr || len == nullptr || *len != sizeof peer) return deny();
    std::memcpy(&peer, addr, sizeof peer);
    if (!valid(peer) || !valid_local(fd, peer)) return deny();
    ++recv_count;
    return count;
}

int main() try {
    int a_fd = -1, b_fd = -1;
    port_a = reserve_port(a_fd);
    port_b = reserve_port(b_fd);
    need(port_a != port_b, "port collision");
    close(a_fd);
    close(b_fd);
    sockaddr_in invalid{};
    invalid.sin_family = AF_INET;
    invalid.sin_addr.s_addr = htonl(0x7f000002); // never sent; negative guard probe
    invalid.sin_port = htons(port_b);
    need(__wrap_sendto(-1, "", 0, 0, reinterpret_cast<sockaddr*>(&invalid), sizeof invalid) == -1
         && errno == EACCES && denied == 1 && send_count == 0, "guard negative failed");
    denied = 0;

    Inbox from_b, from_a;
    CNetUMPHandler a(receive, &from_b), b(receive, &from_a);
    char a_name[] = "FAB-DJ-003-A", b_name[] = "FAB-DJ-003-B";
    char a_id[] = "FAB-A-001", b_id[] = "FAB-B-001";
    a.SetEndpointName(a_name);
    b.SetEndpointName(b_name);
    a.SetProductInstanceID(a_id);
    b.SetProductInstanceID(b_id);
    need(b.InitiateSession(INADDR_LOOPBACK, port_a, port_b, false) == 0, "listener init");
    need(a.InitiateSession(INADDR_LOOPBACK, port_b, port_a, true) == 0, "initiator init");
    pump(a, b, [&]{ return a.GetSessionStatus() == 3 && b.GetSessionStatus() == 3; }, "invite timeout");
    for (auto msg : a_to_b) need(a.SendUMPMessage(msg.data()), "A enqueue");
    for (auto msg : b_to_a) need(b.SendUMPMessage(msg.data()), "B enqueue");
    pump(a, b, [&]{ return from_a.messages.size() >= 5 && from_b.messages.size() >= 5; }, "receive timeout");
    for (unsigned i = 0; i < 20; ++i) {
        a.RunSession(); b.RunSession();
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    compare("A>B", from_a, a_to_b);
    compare("B>A", from_b, b_to_a);
    a.ReactivateSessionInitiatorOnBYE(false);
    a.CloseSession();
    pump(a, b, [&]{ return b.RemotePeerClosedSession(); }, "remote BYE not observed");
    need(bind_count == 2 && send_count > 0 && recv_count > 0 && denied == 0, "UDP guard counters");
    std::printf("PASS open=2 messages=10 remote_bye=1 binds=%u udp_sent=%u udp_received=%u denied=%u negative_guard=1\n",
                bind_count, send_count, recv_count, denied);
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "FAIL: %s\n", e.what());
    return 1;
}
