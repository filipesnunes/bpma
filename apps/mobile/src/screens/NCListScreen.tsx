import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useQuery } from '@tanstack/react-query';
import React from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { nonconformitiesApi } from '../api/endpoints';
import { RootStackParamList } from '../navigation/AppNavigator';

type Props = NativeStackScreenProps<RootStackParamList, 'NonConformities'>;

export const NCListScreen: React.FC<Props> = ({ navigation }) => {
  const ncQuery = useQuery({
    queryKey: ['nonconformities'],
    queryFn: nonconformitiesApi.list,
  });

  if (ncQuery.isLoading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  const items = ncQuery.data ?? [];

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {items.map((nc) => (
        <Pressable key={nc.id} style={styles.card} onPress={() => navigation.navigate('NonConformityDetail', { ncId: nc.id })}>
          <Text style={styles.title}>NC #{nc.id}</Text>
          <Text style={styles.text}>{nc.description}</Text>
          <Text style={styles.meta}>Status: {nc.status}</Text>
          <Text style={styles.meta}>Severidade: {nc.severity}</Text>
        </Pressable>
      ))}
      {items.length === 0 && <Text style={styles.empty}>Nenhuma NC registrada.</Text>}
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
    justifyContent: 'center',
    alignItems: 'center',
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#d7e2ec',
    padding: 12,
  },
  title: {
    fontWeight: '700',
    color: '#15334e',
    marginBottom: 4,
  },
  text: {
    color: '#2f4a60',
    marginBottom: 6,
  },
  meta: {
    color: '#5c7388',
    fontSize: 12,
  },
  empty: {
    color: '#5b7288',
    textAlign: 'center',
    marginTop: 20,
  },
});
