import React from 'react';
import { ActivityIndicator, View } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';

import { useAuth } from '../auth/AuthContext';
import { HomeScreen } from '../screens/HomeScreen';
import { LoginScreen } from '../screens/LoginScreen';
import { NCDetailScreen } from '../screens/NCDetailScreen';
import { NCListScreen } from '../screens/NCListScreen';
import { RecordsScreen } from '../screens/RecordsScreen';
import { TemplateRunScreen } from '../screens/TemplateRunScreen';

export type RootStackParamList = {
  Login: undefined;
  Home: undefined;
  TemplateRun: { templateId: number; templateName: string };
  Records: undefined;
  NonConformities: undefined;
  NonConformityDetail: { ncId: number };
};

const Stack = createNativeStackNavigator<RootStackParamList>();

const Loading = () => (
  <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
    <ActivityIndicator size="large" />
  </View>
);

export const AppNavigator = () => {
  const { loading, tokens } = useAuth();

  if (loading) {
    return <Loading />;
  }

  return (
    <NavigationContainer>
      <Stack.Navigator>
        {!tokens ? (
          <Stack.Screen name="Login" component={LoginScreen} options={{ title: 'Entrar' }} />
        ) : (
          <>
            <Stack.Screen name="Home" component={HomeScreen} options={{ title: 'BPMA' }} />
            <Stack.Screen name="TemplateRun" component={TemplateRunScreen} options={{ title: 'Executar Template' }} />
            <Stack.Screen name="Records" component={RecordsScreen} options={{ title: 'Registros' }} />
            <Stack.Screen name="NonConformities" component={NCListScreen} options={{ title: 'Não Conformidades' }} />
            <Stack.Screen name="NonConformityDetail" component={NCDetailScreen} options={{ title: 'Detalhe da NC' }} />
          </>
        )}
      </Stack.Navigator>
    </NavigationContainer>
  );
};
