import React, { useEffect, useState } from 'react'
import { ScrollView, StyleSheet, Text, View } from 'react-native'
import api from '../services/api'

export default function DashboardScreen() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/vehicles/').then((res) => {
      const list = res.data.results || res.data
      if (list.length > 0) {
        api.get(`/vehicles/${list[0].id}/dashboard/`).then((d) => setData(d.data))
      }
    })
  }, [])

  if (!data) {
    return (
      <View style={styles.container}>
        <Text style={styles.loading}>Loading EV Intelligence...</Text>
      </View>
    )
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: 20 }}>
      <Text style={styles.title}>{data.vehicle.name}</Text>
      <Text style={styles.subtitle}>{data.vehicle.registration_no}</Text>
      <View style={styles.grid}>
        <View style={styles.card}><Text style={styles.label}>SOC</Text><Text style={styles.value}>{data.kpis.soc_pct}%</Text></View>
        <View style={styles.card}><Text style={styles.label}>SOH</Text><Text style={styles.value}>{data.kpis.soh_pct}%</Text></View>
        <View style={styles.card}><Text style={styles.label}>Range</Text><Text style={styles.value}>{data.kpis.estimated_range_km} km</Text></View>
        <View style={styles.card}><Text style={styles.label}>AI Score</Text><Text style={styles.value}>{data.kpis.ai_intelligence_score}/100</Text></View>
      </View>
      <View style={styles.statusCard}>
        <Text style={styles.label}>Diagnostic Status</Text>
        <Text style={styles.statusValue}>{data.kpis.vehicle_status}</Text>
        <Text style={styles.note}>{data.prototype_note}</Text>
      </View>
    </ScrollView>
  )
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#070B14' },
  loading: { color: '#06B6D4', textAlign: 'center', marginTop: 120 },
  title: { color: '#fff', fontSize: 24, fontWeight: '700' },
  subtitle: { color: '#94a3b8', fontSize: 12, marginBottom: 20 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  card: { width: '48%', backgroundColor: '#0F172A', borderRadius: 16, padding: 16, borderWidth: 1, borderColor: '#1e293b' },
  label: { color: '#94a3b8', fontSize: 12 },
  value: { color: '#06B6D4', fontSize: 24, fontWeight: '800', marginTop: 4 },
  statusCard: { marginTop: 16, backgroundColor: '#0F172A', borderRadius: 16, padding: 16, borderWidth: 1, borderColor: '#1e293b' },
  statusValue: { color: '#10B981', fontSize: 20, fontWeight: '700', marginTop: 4 },
  note: { color: '#64748b', fontSize: 11, marginTop: 8 },
})
