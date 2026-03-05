import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import React, { useState } from 'react';
import { ActivityIndicator, Alert, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';

import { nonconformitiesApi } from '../api/endpoints';
import { RootStackParamList } from '../navigation/AppNavigator';

type Props = NativeStackScreenProps<RootStackParamList, 'NonConformityDetail'>;

export const NCDetailScreen: React.FC<Props> = ({ route, navigation }) => {
  const { ncId } = route.params;
  const queryClient = useQueryClient();
  const [closureNote, setClosureNote] = useState('');

  const detailQuery = useQuery({
    queryKey: ['nonconformity', ncId],
    queryFn: () => nonconformitiesApi.detail(ncId),
  });

  const closeMutation = useMutation({
    mutationFn: () => nonconformitiesApi.close(ncId, closureNote),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nonconformities'] });
      queryClient.invalidateQueries({ queryKey: ['nonconformity', ncId] });
      Alert.alert('NC encerrada', 'A não conformidade foi encerrada com sucesso.');
      navigation.goBack();
    },
    onError: () => {
      Alert.alert('Erro', 'Não foi possível encerrar a NC.');
    },
  });

  if (detailQuery.isLoading || !detailQuery.data) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  const nc = detailQuery.data;

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>NC #{nc.id}</Text>
      <Text style={styles.line}>Status: {nc.status}</Text>
      <Text style={styles.line}>Severidade: {nc.severity}</Text>
      <Text style={styles.label}>Descrição</Text>
      <Text style={styles.description}>{nc.description}</Text>

      <Text style={styles.label}>Ação corretiva</Text>
      <Text style={styles.description}>{nc.corrective_action || 'Sem ação registrada.'}</Text>

      {nc.status !== 'closed' && (
        <>
          <Text style={styles.label}>Nota de encerramento</Text>
          <TextInput
            style={styles.input}
            value={closureNote}
            onChangeText={setClosureNote}
            placeholder="Descreva a evidência/encerramento"
            multiline
          />
          <Pressable style={styles.closeButton} onPress={() => closeMutation.mutate()}>
            <Text style={styles.closeButtonText}>Encerrar NC</Text>
          </Pressable>
        </>
      )}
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
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  title: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1a354f',
    marginBottom: 8,
  },
  line: {
    color: '#3e5b73',
    marginBottom: 4,
  },
  label: {
    fontWeight: '700',
    color: '#1e3a55',
    marginTop: 10,
    marginBottom: 6,
  },
  description: {
    color: '#304a61',
    backgroundColor: '#fff',
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#d6e2ec',
    padding: 10,
  },
  input: {
    minHeight: 100,
    textAlignVertical: 'top',
    borderWidth: 1,
    borderColor: '#b8c8d6',
    borderRadius: 10,
    backgroundColor: '#fff',
    padding: 10,
  },
  closeButton: {
    marginTop: 12,
    borderRadius: 10,
    backgroundColor: '#0f587f',
    alignItems: 'center',
    paddingVertical: 12,
  },
  closeButtonText: {
    color: '#fff',
    fontWeight: '700',
  },
});
