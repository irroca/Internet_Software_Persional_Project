package com.example.demo.auth.service;

import com.example.demo.auth.dto.*;
import com.example.demo.auth.entity.UserEntity;
import com.example.demo.auth.mapper.UserMapper;
import com.example.demo.auth.util.JwtUtil;
import com.example.demo.common.BusinessException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
public class AuthService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

    public AuthService(UserMapper userMapper, PasswordEncoder passwordEncoder, JwtUtil jwtUtil) {
        this.userMapper = userMapper;
        this.passwordEncoder = passwordEncoder;
        this.jwtUtil = jwtUtil;
    }

    /**
     * 用户登录
     */
    public AuthResponse login(LoginRequest request) {
        // 1. 查询用户
        UserEntity user = userMapper.findByUsername(request.getUsername());
        if (user == null) {
            throw new BusinessException(40100, "用户名或密码错误");
        }

        // 2. 验证密码
        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new BusinessException(40100, "用户名或密码错误");
        }

        // 3. 检查用户状态
        if (user.getStatus() != 1) {
            throw new BusinessException(40300, "账号已被禁用");
        }

        // 4. 生成Token
        String token = jwtUtil.generateToken(user.getUsername(), user.getId());

        // 5. 返回结果
        return new AuthResponse(token, toUserVO(user));
    }

    /**
     * 用户注册
     */
    @Transactional
    public AuthResponse register(RegisterRequest request) {
        // 1. 检查用户名是否存在
        if (userMapper.countByUsername(request.getUsername()) > 0) {
            throw new BusinessException(40001, "用户名已存在");
        }

        // 2. 检查邮箱是否存在（如果提供了邮箱）
        if (request.getEmail() != null && !request.getEmail().isEmpty()) {
            if (userMapper.countByEmail(request.getEmail()) > 0) {
                throw new BusinessException(40002, "邮箱已被使用");
            }
        }

        // 3. 创建用户实体
        UserEntity user = new UserEntity();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setNickname(request.getNickname() != null ? request.getNickname() : request.getUsername());
        user.setEmail(request.getEmail());
        user.setAvatar("https://api.dicebear.com/7.x/avataaars/svg?seed=" + request.getUsername());
        user.setStatus(1);
        user.setCreatedAt(LocalDateTime.now());
        user.setUpdatedAt(LocalDateTime.now());

        // 4. 保存用户
        userMapper.insert(user);

        // 5. 生成Token
        String token = jwtUtil.generateToken(user.getUsername(), user.getId());

        // 6. 返回结果
        return new AuthResponse(token, toUserVO(user));
    }

    /**
     * 获取当前用户信息
     */
    public UserVO getCurrentUser(Long userId) {
        UserEntity user = userMapper.findById(userId);
        if (user == null) {
            throw new BusinessException(40400, "用户不存在");
        }
        return toUserVO(user);
    }

    /**
     * 转换为UserVO
     */
    private UserVO toUserVO(UserEntity entity) {
        return UserVO.builder()
                .id(entity.getId())
                .username(entity.getUsername())
                .nickname(entity.getNickname())
                .email(entity.getEmail())
                .avatar(entity.getAvatar())
                .status(entity.getStatus())
                .createdAt(entity.getCreatedAt())
                .build();
    }
}
