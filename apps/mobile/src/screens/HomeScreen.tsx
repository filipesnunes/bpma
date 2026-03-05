import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useQuery } from '@tanstack/react-query';
import React from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { dashboardApi, templatesApi } from '../api/endpoints';
import { useAuth } from '../auth/AuthContext';
import { RootStackParamList } from '../navigation/AppNavigator';

type Props = NativeStackScreenProps<RootStackParamList, 'Home'>;

export const HomeScreen: React.FC<Props> = ({ navigation }) => {
  const { signOut, user } = useAuth();

  const dashboardQuery = useQuery({
    queryKey: ['dashboard-home'],
    queryFn: dashboardApi.home,
  });

  const templatesQuery = useQuery({
    queryKey: ['templates'],
    queryFn: templatesApi.list,
  });

  const isLoading = dashboardQuery.isLoading || templatesQuery.isLoading;

  if (isLoading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  const dashboard = dashboardQuery.data;
  const templates = templatesQuery.data ?? [];

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.welcome}>Olá, {user?.name}</Text>
      <Text style={styles.role}>Perfil: {user?.role}</Text>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Pendências do dia</Text>
        {(dashboard?.pending_by_template ?? []).map((item) => (
          <Text key={item.template_id} style={styles.lineItem}>
            • {item.template_name} ({item.missing_runs} pendente)
          </Text>
        ))}
        {dashboard?.pending_by_template?.length === 0 && <Text style={styles.muted}>Sem pendências hoje.</Text>}
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Alertas de NC</Text>
        {(dashboard?.nonconformity_alerts ?? []).slice(0, 5).map((alert, index) => (
          <Text key={`${alert.reference_id}-${index}`} style={styles.lineItem}>
            • {alert.message}
          </Text>
        ))}
        {dashboard?.nonconformity_alerts?.length === 0 && <Text style={styles.muted}>Sem alertas ativos.</Text>}
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Atrasos</Text>
        {(dashboard?.overdue_items ?? []).map((item, index) => (
          <Text key={`${item.type}-${index}`} style={styles.lineItem}>
            • {item.message} ({item.days_overdue} dias)
          </Text>
        ))}
        {dashboard?.overdue_items?.length === 0 && <Text style={styles.muted}>Sem atrasos críticos.</Text>}
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Executar template</Text>
        {templates.map((template) => (
          <Pressable
            key={template.id}
            style={styles.templateButton}
            onPress={() => navigation.navigate('TemplateRun', { templateId: template.id, templateName: template.name })}
          >
            <Text style={styles.templateButtonText}>{template.name}</Text>
          </Pressable>
        ))}
      </View>

      <View style={styles.rowActions}>
        <Pressable style={styles.secondaryButton} onPress={() => navigation.navigate('Records')}>
          <Text style={styles.secondaryButtonText}>Registros</Text>
        </Pressable>
        <Pressable style={styles.secondaryButton} onPress={() => navigation.navigate('NonConformities')}>
          <Text style={styles.secondaryButtonText}>NCs</Text>
        </Pressable>
      </View>

      <Pressable style={styles.logoutButton} onPress={signOut}>
        <Text style={styles.logoutText}>Sair</Text>
      </Pressable>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#eef3f8',
  },
  content: {
    padding: 16,
    gap: 12,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  welcome: {
    fontSize: 20,
    fontWeight: '700',
    color: '#16314d',
  },
  role: {
    color: '#4d6b86',
    marginBottom: 6,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 14,
    padding: 14,
    borderWidth: 1,
    borderColor: '#d9e2eb',
  },
  cardTitle: {
    fontWeight: '700',
    color: '#1e3a56',
    marginBottom: 6,
  },
  lineItem: {
    color: '#2f4a63',
    marginBottom: 4,
  },
  muted: {
    color: '#70869a',
  },
  templateButton: {
    backgroundColor: '#0f4f73',
    borderRadius: 10,
    paddingVertical: 10,
    paddingHorizontal: 12,
    marginBottom: 8,
  },
  templateButtonText: {
    color: '#fff',
    fontWeight: '600',
  },
  rowActions: {
    flexDirection: 'row',
    gap: 10,
  },
  secondaryButton: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#91a6ba',
    borderRadius: 10,
    alignItems: 'center',
    paddingVertical: 10,
    backgroundColor: '#fff',
  },
  secondaryButtonText: {
    color: '#20394f',
    fontWeight: '600',
  },
  logoutButton: {
    marginTop: 8,
    borderRadius: 10,
    alignItems: 'center',
    paddingVertical: 10,
    backgroundColor: '#9b2f2f',
  },
  logoutText: {
    color: '#fff',
    fontWeight: '700',
  },
});
