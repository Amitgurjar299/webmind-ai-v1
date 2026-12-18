package com.webmind.service;

import com.webmind.dto.request.LoginRequest;
import com.webmind.dto.request.RegisterRequest;
import com.webmind.dto.response.AuthResponse;
import com.webmind.entity.User;
import com.webmind.exception.ConflictException;
import com.webmind.exception.UnauthorizedException;
import com.webmind.repository.UserRepository;
import com.webmind.security.JwtTokenProvider;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.util.Optional;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class AuthServiceTest {

    @Mock UserRepository userRepository;
    @Mock PasswordEncoder passwordEncoder;
    @Mock JwtTokenProvider tokenProvider;
    @InjectMocks AuthService authService;

    @BeforeEach
    void setUp() {
        when(tokenProvider.generateToken(anyString(), anyLong())).thenReturn("mocked-jwt");
    }

    @Test
    void register_newUser_success() {
        RegisterRequest req = new RegisterRequest();
        req.setUsername("alice");
        req.setEmail("alice@example.com");
        req.setPassword("Password123");

        when(userRepository.existsByUsername("alice")).thenReturn(false);
        when(userRepository.existsByEmail("alice@example.com")).thenReturn(false);
        when(passwordEncoder.encode("Password123")).thenReturn("hashed");

        User saved = User.builder().id(1L).username("alice").email("alice@example.com")
                .passwordHash("hashed").build();
        when(userRepository.save(any(User.class))).thenReturn(saved);

        AuthResponse response = authService.register(req);

        assertThat(response.getUsername()).isEqualTo("alice");
        assertThat(response.getToken()).isEqualTo("mocked-jwt");
        verify(userRepository).save(any(User.class));
    }

    @Test
    void register_duplicateUsername_throwsConflict() {
        RegisterRequest req = new RegisterRequest();
        req.setUsername("alice");
        req.setEmail("other@example.com");
        req.setPassword("Password123");

        when(userRepository.existsByUsername("alice")).thenReturn(true);

        assertThatThrownBy(() -> authService.register(req))
                .isInstanceOf(ConflictException.class);
    }

    @Test
    void login_correctCredentials_returnsToken() {
        LoginRequest req = new LoginRequest();
        req.setUsername("alice");
        req.setPassword("Password123");

        User user = User.builder().id(1L).username("alice")
                .passwordHash("hashed").build();
        when(userRepository.findByUsername("alice")).thenReturn(Optional.of(user));
        when(passwordEncoder.matches("Password123", "hashed")).thenReturn(true);

        AuthResponse response = authService.login(req);

        assertThat(response.getToken()).isEqualTo("mocked-jwt");
    }

    @Test
    void login_wrongPassword_throwsUnauthorized() {
        LoginRequest req = new LoginRequest();
        req.setUsername("alice");
        req.setPassword("WrongPass1");

        User user = User.builder().id(1L).username("alice")
                .passwordHash("hashed").build();
        when(userRepository.findByUsername("alice")).thenReturn(Optional.of(user));
        when(passwordEncoder.matches("WrongPass1", "hashed")).thenReturn(false);

        assertThatThrownBy(() -> authService.login(req))
                .isInstanceOf(UnauthorizedException.class);
    }

    @Test
    void login_unknownUser_throwsUnauthorized() {
        LoginRequest req = new LoginRequest();
        req.setUsername("ghost");
        req.setPassword("Password123");

        when(userRepository.findByUsername("ghost")).thenReturn(Optional.empty());

        assertThatThrownBy(() -> authService.login(req))
                .isInstanceOf(UnauthorizedException.class);
    }
}
