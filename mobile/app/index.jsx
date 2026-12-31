import React, { useState } from 'react'
import { Alert, Pressable, StyleSheet, Text, TextInput, View } from 'react-native'
import * as SecureStore from 'expo-secure-store'
import { router } from 'expo-router'
import api from '../services/api'

export default function IndexScreen() {
  const [email, setEmail] = useState('owner@evintel.dev')
  const [password, setPassword] = useState('DemoPass123!')

  const handleLogin = async () => {
    try {
      const { data } = await api.post('/auth/login/', { email, password })
      await SecureStore.setItemAsync('ev_access_token', data.access)
      await SecureStore.setItemAsync('ev_refresh_token', data.refresh)
      router.replace('/dashboard')
    } catch {
      Alert.alert('Login failed', 'Check credentials and ensure the Django backend is running.')
    }
  }

  return (
    <View style={styles.container}>
      <Text style={styles.brand}>VoltAI EV</Text>
      <Text style={styles.subtitle}>Mobile Driver Intelligence</Text>
      <TextInput value={email} onChangeText={setEmail} placeholder="Email" placeholderTextColor="#64748b" style={styles.input} autoCapitalize="none" />
      <TextInput value={password} onChangeText={setPassword} placeholder="Password" placeholderTextColor="#64748b" style={styles.input} secureTextEntry />
      <Pressable onPress={handleLogin} style={styles.button}>
        <Text style={styles.buttonText}>Sign In</Text>
      </Pressable>
    </View>
  )
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#070B14', justifyContent: 'center', padding: 24 },
  brand: { fontSize: 32, fontWeight: '800', color: '#06B6D4', textAlign: 'center' },
  subtitle: { fontSize: 13, color: '#94a3b8', textAlign: 'center', marginBottom: 32 },
  input: { backgroundColor: '#0F172A', borderColor: '#334155', borderWidth: 1, borderRadius: 12, padding: 14, color: '#fff', marginBottom: 12 },
  button: { backgroundColor: '#06B6D4', borderRadius: 12, padding: 14, alignItems: 'center', marginTop: 8 },
  buttonText: { color: '#070B14', fontWeight: '700', fontSize: 15 },
})
