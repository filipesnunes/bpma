import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useMutation, useQuery } from '@tanstack/react-query';
import { CameraView, useCameraPermissions } from 'expo-camera';
import React, { useMemo, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';

import { attachmentsApi, runsApi, templatesApi } from '../api/endpoints';
import { DynamicField } from '../components/DynamicField';
import { RootStackParamList } from '../navigation/AppNavigator';
import { RunItemInput } from '../types/api';

type Props = NativeStackScreenProps<RootStackParamList, 'TemplateRun'>;

export const TemplateRunScreen: React.FC<Props> = ({ navigation, route }) => {
  const { templateId, templateName } = route.params;
  const [values, setValues] = useState<Record<string, any>>({});
  const [nonconformingKeys, setNonconformingKeys] = useState<Set<string>>(new Set());
  const [correctiveAction, setCorrectiveAction] = useState('');
  const [photoUri, setPhotoUri] = useState<string | null>(null);
  const [cameraVisible, setCameraVisible] = useState(false);
  const [permission, requestPermission] = useCameraPermissions();
  const cameraRef = useRef<CameraView | null>(null);

  const templateQuery = useQuery({
    queryKey: ['template', templateId],
    queryFn: () => templatesApi.get(templateId),
  });

  const submitMutation = useMutation({
    mutationFn: async () => {
      const template = templateQuery.data;
      if (!template) {
        throw new Error('Template não carregado');
      }

      const items: RunItemInput[] = template.fields.map((field) => {
        const fieldValue = values[field.key];
        const isChecklistNc =
          field.field_type === 'checklist' &&
          fieldValue &&
          Object.values(fieldValue).some((status) => String(status).toUpperCase() === 'NC');

        const isNc = nonconformingKeys.has(field.key) || isChecklistNc;

        return {
          field_id: field.id,
          field_key: field.key,
          value_json: fieldValue ?? null,
          is_nonconformity: isNc,
        };
      });

      const runDate = values.date || new Date().toISOString().slice(0, 10);
      const shift = values.shift || null;

      const runResponse = await runsApi.create({
        template_id: template.id,
        run_date: runDate,
        shift,
        corrective_action_summary: correctiveAction || undefined,
        items,
      });

      if (photoUri) {
        await attachmentsApi.upload({
          uri: photoUri,
          fileName: `evidencia-${Date.now()}.jpg`,
          mimeType: 'image/jpeg',
          runId: runResponse.run.id,
        });
      }

      return runResponse;
    },
    onSuccess: (result) => {
      const criticalIssues = result.issues.filter((issue) => issue.critical);
      const message = criticalIssues.length
        ? `Run salvo com NC automática (#${result.opened_nonconformity_id ?? 'N/A'}).`
        : 'Run salvo com sucesso.';
      Alert.alert('Execução registrada', message);
      navigation.goBack();
    },
    onError: () => {
      Alert.alert('Erro', 'Não foi possível registrar a execução. Verifique os dados e tente novamente.');
    },
  });

  const orderedFields = useMemo(
    () => [...(templateQuery.data?.fields ?? [])].sort((a, b) => a.order_index - b.order_index),
    [templateQuery.data?.fields],
  );

  const handleFieldChange = (key: string, value: any, isNonconformity?: boolean) => {
    setValues((prev) => ({ ...prev, [key]: value }));

    setNonconformingKeys((prev) => {
      const next = new Set(prev);
      if (isNonconformity) {
        next.add(key);
      } else {
        next.delete(key);
      }
      return next;
    });
  };

  const openCamera = async () => {
    if (!permission?.granted) {
      const response = await requestPermission();
      if (!response.granted) {
        Alert.alert('Permissão negada', 'A câmera é necessária para anexar evidências.');
        return;
      }
    }
    setCameraVisible(true);
  };

  const takePicture = async () => {
    if (!cameraRef.current) {
      return;
    }

    const result = await cameraRef.current.takePictureAsync({ quality: 0.7 });
    if (result?.uri) {
      setPhotoUri(result.uri);
      setCameraVisible(false);
    }
  };

  if (templateQuery.isLoading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (!templateQuery.data) {
    return (
      <View style={styles.center}>
        <Text>Template não encontrado.</Text>
      </View>
    );
  }

  return (
    <>
      <ScrollView style={styles.container} contentContainerStyle={styles.content}>
        <Text style={styles.title}>{templateName}</Text>

        {orderedFields.map((field) => (
          <DynamicField
            key={field.id}
            field={field}
            value={values[field.key]}
            onChange={(value, isNonconformity) => handleFieldChange(field.key, value, isNonconformity)}
          />
        ))}

        <Text style={styles.label}>Ação corretiva geral</Text>
        <TextInput
          style={[styles.input, styles.textarea]}
          value={correctiveAction}
          onChangeText={setCorrectiveAction}
          placeholder="Descreva a ação corretiva, quando aplicável"
          multiline
        />

        <Pressable style={styles.photoButton} onPress={openCamera}>
          <Text style={styles.photoButtonText}>{photoUri ? 'Repetir foto' : 'Capturar foto de evidência'}</Text>
        </Pressable>
        {photoUri ? <Text style={styles.photoInfo}>Foto pronta para upload.</Text> : null}

        <Pressable style={styles.submitButton} onPress={() => submitMutation.mutate()} disabled={submitMutation.isPending}>
          {submitMutation.isPending ? <ActivityIndicator color="#fff" /> : <Text style={styles.submitText}>Salvar execução</Text>}
        </Pressable>
      </ScrollView>

      <Modal visible={cameraVisible} animationType="slide">
        <View style={styles.cameraContainer}>
          <CameraView style={styles.camera} ref={cameraRef} />
          <View style={styles.cameraActions}>
            <Pressable style={styles.cameraButton} onPress={() => setCameraVisible(false)}>
              <Text style={styles.cameraButtonText}>Cancelar</Text>
            </Pressable>
            <Pressable style={styles.cameraButtonPrimary} onPress={takePicture}>
              <Text style={styles.cameraButtonText}>Capturar</Text>
            </Pressable>
          </View>
        </View>
      </Modal>
    </>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#edf3f9',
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
    color: '#16344f',
    marginBottom: 12,
  },
  label: {
    fontWeight: '700',
    color: '#17324c',
    marginBottom: 6,
  },
  input: {
    borderWidth: 1,
    borderColor: '#b8c8d6',
    borderRadius: 10,
    backgroundColor: '#fff',
    paddingHorizontal: 12,
    paddingVertical: 10,
    marginBottom: 12,
  },
  textarea: {
    minHeight: 96,
    textAlignVertical: 'top',
  },
  photoButton: {
    borderWidth: 1,
    borderColor: '#6f879b',
    borderRadius: 10,
    alignItems: 'center',
    paddingVertical: 10,
    backgroundColor: '#fff',
    marginBottom: 8,
  },
  photoButtonText: {
    color: '#264963',
    fontWeight: '600',
  },
  photoInfo: {
    color: '#48657d',
    marginBottom: 12,
  },
  submitButton: {
    backgroundColor: '#0e5478',
    borderRadius: 10,
    alignItems: 'center',
    paddingVertical: 12,
    marginBottom: 24,
  },
  submitText: {
    color: '#fff',
    fontWeight: '700',
  },
  cameraContainer: {
    flex: 1,
    backgroundColor: '#000',
  },
  camera: {
    flex: 1,
  },
  cameraActions: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    padding: 16,
    backgroundColor: '#0d1c2b',
  },
  cameraButton: {
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#a9bac8',
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  cameraButtonPrimary: {
    borderRadius: 8,
    backgroundColor: '#1f7db0',
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  cameraButtonText: {
    color: '#fff',
    fontWeight: '600',
  },
});
