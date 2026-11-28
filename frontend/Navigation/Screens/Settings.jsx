
import {Switch, View, Text, ScrollView, StyleSheet, SafeAreaView, TouchableOpacity} from  'react-native';
import {FontAwesome} from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import {useState} from 'react';
import {createContext,useContext} from 'react'
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import PrivacyPolicy from './PrivacyPolicy'
import TermsAndConditions from './TermsAndConditions';
import axios from 'axios'
import { Alert } from 'react-native';

const Stack = createNativeStackNavigator();

function SettingsScreen({navigation}){




const [isDarkMode,setIsDarkMode]=useState('false')

const [isDeleting, setIsDeleting] = useState(false);

const deleteChat = async () => {

    try {

      setIsDeleting(true);

      const response = await axios.delete(
        'http://192.168.1.133:8000/delete-messages'
      );

      console.log(response.data);

      Alert.alert(
        'Success',
        'Saved chat messages have been deleted.'
      );

    } catch (error) {

      console.error(error.response?.data || error.message);

      Alert.alert(
        'Error',
        'Unable to delete chat messages.'
      );

    } finally {

      setIsDeleting(false);

    }
  };



return (
  <LinearGradient style={styles.GradientStyle} colors={['#0f0c29', '#302b63', '#24243e']} >
  <SafeAreaView style ={styles.container} >
  
  <ScrollView>
  <FontAwesome name="cog" size={24} color="black" style={styles.icon} />
  <View style={styles.switchContainer}>
  <Text style = {{color:'white'}} > Dark Mode</Text>
  <Switch value = {isDarkMode} onValueChange={setIsDarkMode}/>
  </View>
  



<View>
<TouchableOpacity onPress= {deleteChat}>
<Text style = {{color:'white'}}> {isDeleting ? 'Deleting...' : 'Delete Saved Chat'} </Text>
</TouchableOpacity>
</View>
<View style={{ position:'absolute',top:300,right:70,}}>
  <View>
<TouchableOpacity style ={{flexDirection:'row',alignItems:'center',marginBottom:20}} onPress  = {() => navigation.navigate('PrivacyPolicy')}>
<FontAwesome style={{position:'relative',zIndex:5,top:15,left:55}} name="lock" color='black' size={20} />
<Text style={styles.ButtonStyle1}  >Privacy Policy</Text>
</TouchableOpacity>
</View>
<View>
<TouchableOpacity style={{flexDirection:'row',alignItems:'center',marginBottom:20}} onPress={() => navigation.navigate('TermsAndConditions')}>
<FontAwesome style ={{position:'relative', zIndex:5, left:55,top:15}} name="file-text-o" color='black' size={20} />
<Text style={styles.ButtonStyle1}  >Terms and Conditions</Text>
</TouchableOpacity>
</View>
<View>
<TouchableOpacity style={{flexDirection:'row',alignItems:'center',marginBottom:20}}>
<FontAwesome style ={{position:'relative', left:55, top:15, zIndex: 5}} name="life-ring" color='black' size={20} />
<Text style={styles.ButtonStyle1}  >Support</Text>
</TouchableOpacity>
</View>

 </View>
  </ScrollView>
  </SafeAreaView>
  </LinearGradient>



 )

}

export default function Settings() {
  return (
    <Stack.Navigator>
      <Stack.Screen
        name="SettingsHome"
        component={SettingsScreen}
        options={{ headerShown: false }}
      />

      <Stack.Screen
        name="PrivacyPolicy"
        component={PrivacyPolicy}
        options={{
          title: 'Privacy Policy',
          headerBackTitle: 'Settings'
        }}
      />

      <Stack.Screen
  name="TermsAndConditions"
  component={TermsAndConditions}
  options={{
    title: 'Terms and Conditions',
    headerBackTitle: 'Settings'
  }}
/>
    </Stack.Navigator>
  );
}

const styles = StyleSheet.create({

  container: {
    flex: 1,
  },

  switchContainer: {
    flexDirection:'row',
    justifyContent:'space-between',
    paddingHorizontal:20,
  },

    GradientStyle: {
      flex:1,
    },
    icon: {
      alignSelf: 'center',
      marginBottom: 20,
    },

    ButtonStyle1: {
      backgroundColor: 'white',
      borderRadius: 30,
      padding: 10,
      marginTop: 20,
      marginLeft:10,
      marginBottom:-10,
      width: 300,
      height:50,
     color: 'purple',
     textAlign:'center',
     lineHeight:20,
     fontSize:20,
     borderWidth:3,
     borderColor: 'purple'
  },



  }
)