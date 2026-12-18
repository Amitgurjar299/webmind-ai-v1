package com.webmind.security;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class JwtTokenProviderTest {

    private JwtTokenProvider tokenProvider;

    private static final String SECRET =
            "test_secret_that_is_at_least_64_characters_long_for_hs512_testing";
    private static final long EXPIRATION = 86400000L;

    @BeforeEach
    void setUp() {
        tokenProvider = new JwtTokenProvider(SECRET, EXPIRATION);
    }

    @Test
    void generateToken_thenValidateSuccessfully() {
        String token = tokenProvider.generateToken("testuser", 1L);
        assertThat(token).isNotBlank();
        assertThat(tokenProvider.validateToken(token)).isTrue();
    }

    @Test
    void extractUsername_fromToken() {
        String token = tokenProvider.generateToken("alice", 42L);
        assertThat(tokenProvider.getUsernameFromToken(token)).isEqualTo("alice");
    }

    @Test
    void extractUserId_fromToken() {
        String token = tokenProvider.generateToken("alice", 42L);
        assertThat(tokenProvider.getUserIdFromToken(token)).isEqualTo(42L);
    }

    @Test
    void invalidToken_shouldNotValidate() {
        assertThat(tokenProvider.validateToken("invalid.token.value")).isFalse();
    }

    @Test
    void expiredToken_shouldNotValidate() {
        JwtTokenProvider shortLived = new JwtTokenProvider(SECRET, 1L); // 1 ms
        String token = shortLived.generateToken("bob", 99L);
        try { Thread.sleep(10); } catch (InterruptedException ignored) {}
        assertThat(shortLived.validateToken(token)).isFalse();
    }
}
