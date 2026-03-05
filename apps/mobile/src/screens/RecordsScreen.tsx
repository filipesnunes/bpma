import { useQuery } from '@tanstack/react-query';
import React from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';

import { runsApi, templatesApi } from '../api/endpoints';

export const RecordsScreen = () => {
  const runsQuery = useQuery({ queryKey: ['runs'], queryFn: runsApi.list });
  const templatesQuery = useQuery({ queryKey: ['templates'], queryFn: templatesApi.list });

  if (runsQuery.isLoading || templatesQuery.isLoading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  const templatesById = new Map((templatesQuery.data ?? []).map((template) => [template.id, template.name]));
  const runs = runsQuery.data ?? [];

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {runs.map((run) => (
        <View key={run.id} style={styles.card}>
          <Text style={styles.title}>{templatesById.get(run.template_id) ?? `Template ${run.template_id}`}</Text>
          <Text style={styles.text}>Data: {run.run_date}</Text>
          <Text style={styles.text}>Turno: {run.shift || 'N/A'}</Text>
          <Text style={[styles.badge, run.has_nonconformity ? styles.badgeDanger : styles.badgeOk]}>
            {run.has_nonconformity ? 'Com NC' : 'Conforme'}
          </Text>
        </View>
      ))}
      {runs.length === 0 && <Text style={styles.empty}>Nenhum registro encontrado.</Text>}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#edf3f8',
  },
  content: {
    padding: 16,
    gap: 10,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#d6e2ec',
  },
  title: {
    fontWeight: '700',
    color: '#15344f',
    marginBottom: 4,
  },
  text: {
    color: '#3b536a',
  },
  badge: {
    marginTop: 8,
    alignSelf: 'flex-start',
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 4,
    color: '#fff',
    fontWeight: '700',
  },
  badgeOk: {
    backgroundColor: '#28764f',
  },
  badgeDanger: {
    backgroundColor: '#a73737',
  },
  empty: {
    color: '#587086',
    textAlign: 'center',
    marginTop: 20,
  },
});
