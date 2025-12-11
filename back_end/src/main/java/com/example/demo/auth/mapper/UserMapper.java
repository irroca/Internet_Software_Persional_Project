package com.example.demo.auth.mapper;

import com.example.demo.auth.entity.UserEntity;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface UserMapper {
    // 根据用户名查询
    UserEntity findByUsername(@Param("username") String username);
    
    // 根据ID查询
    UserEntity findById(@Param("id") Long id);
    
    // 根据邮箱查询
    UserEntity findByEmail(@Param("email") String email);
    
    // 插入新用户
    int insert(UserEntity user);
    
    // 更新用户信息
    int update(UserEntity user);
    
    // 检查用户名是否存在
    int countByUsername(@Param("username") String username);
    
    // 检查邮箱是否存在
    int countByEmail(@Param("email") String email);
}
